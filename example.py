#!/usr/bin/env python3
"""
Locally hosted Snake game. Run with: python example.py
Opens in your default browser at http://localhost:8000
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import webbrowser
import threading
import urllib.parse

SNAKE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Snake Game</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@600;800&family=IBM+Plex+Mono:wght@400;600&display=swap" rel="stylesheet">
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      background: #0a0a0a;
      font-family: 'IBM Plex Mono', 'SF Mono', monospace;
      color: #e8e8e8;
      position: relative;
      overflow: hidden;
    }
    body::before {
      content: '';
      position: absolute;
      inset: 0;
      background: radial-gradient(ellipse 80% 50% at 50% 0%, rgba(255, 102, 0, 0.08) 0%, transparent 60%),
                  radial-gradient(ellipse 60% 40% at 50% 100%, rgba(255, 140, 0, 0.05) 0%, transparent 50%);
      pointer-events: none;
    }
    h1 {
      margin-bottom: 1rem;
      font-family: 'Orbitron', sans-serif;
      font-size: 2.25rem;
      font-weight: 800;
      letter-spacing: 0.2em;
      color: #ff6600;
      text-shadow: 0 0 30px rgba(255, 102, 0, 0.5),
                  0 0 60px rgba(255, 102, 0, 0.25);
      position: relative;
    }
    .game-container {
      position: relative;
      border-radius: 12px;
      overflow: hidden;
      border: 2px solid #ff6600;
      box-shadow: 0 0 30px rgba(255, 102, 0, 0.2),
                  inset 0 0 60px rgba(0, 0, 0, 0.5);
    }
    canvas {
      display: block;
      background: #0f0f0f;
      border: none;
    }
    .score-panel {
      display: flex;
      justify-content: space-between;
      width: 400px;
      margin-top: 1rem;
      padding: 0.75rem 1.25rem;
      background: rgba(255, 102, 0, 0.08);
      border: 1px solid rgba(255, 102, 0, 0.3);
      border-radius: 8px;
      font-size: 1rem;
      font-weight: 600;
    }
    .score-panel span { color: #ff6600; }
    .controls {
      margin-top: 1rem;
      font-size: 0.85rem;
      color: #888;
      letter-spacing: 0.05em;
    }
    .controls kbd {
      background: rgba(255, 102, 0, 0.15);
      color: #ff6600;
      padding: 0.15em 0.4em;
      border-radius: 4px;
      border: 1px solid rgba(255, 102, 0, 0.3);
    }
    .overlay {
      position: absolute;
      inset: 0;
      background: rgba(0, 0, 0, 0.92);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 1.25rem;
    }
    .overlay.hidden { display: none; }
    .game-over-overlay {
      position: fixed;
      inset: 0;
      z-index: 100;
      animation: fadeIn 0.5s ease-out;
    }
    .game-over-overlay.hidden { animation: none; }
    @keyframes fadeIn {
      from { opacity: 0; }
      to { opacity: 1; }
    }
    .overlay h2 {
      font-family: 'Orbitron', sans-serif;
      font-size: 1.5rem;
      color: #fff;
      letter-spacing: 0.1em;
    }
    .overlay button {
      padding: 0.85rem 2.5rem;
      font-size: 1rem;
      font-family: 'Orbitron', sans-serif;
      font-weight: 600;
      letter-spacing: 0.15em;
      background: #ff6600;
      border: 2px solid #ff8533;
      border-radius: 8px;
      cursor: pointer;
      color: #0a0a0a;
      transition: all 0.2s ease;
    }
    .overlay button:hover {
      background: #ff8533;
      box-shadow: 0 0 25px rgba(255, 102, 0, 0.6);
      transform: translateY(-2px);
    }
    .overlay button:focus {
      outline: 2px solid #ff8533;
      outline-offset: 3px;
    }
    .game-container.shake {
      animation: shake 0.15s ease-in-out infinite;
    }
    @keyframes shake {
      0%, 100% { transform: translate(0, 0); }
      25% { transform: translate(-6px, -4px); }
      50% { transform: translate(6px, 4px); }
      75% { transform: translate(-4px, 4px); }
    }
    .countdown-banner {
      position: absolute;
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      font-family: 'Orbitron', sans-serif;
      font-size: 4rem;
      font-weight: 800;
      color: #ff6600;
      text-shadow: 0 0 30px rgba(255, 102, 0, 0.8),
                  0 0 60px rgba(255, 102, 0, 0.4);
      z-index: 10;
      pointer-events: none;
    }
    .countdown-banner.hidden { display: none; }
    body.dissolving .dissolve-target {
      animation: dissolve 1.8s ease-out forwards;
    }
    @keyframes dissolve {
      0% {
        opacity: 1;
        filter: blur(0);
      }
      100% {
        opacity: 0;
        filter: blur(12px);
      }
    }
  </style>
</head>
<body>
  <div class="dissolve-target">
  <h1>Snake</h1>
  <div class="game-container" id="gameContainer">
    <canvas id="canvas" width="400" height="400"></canvas>
    <div id="countdownBanner" class="countdown-banner hidden"></div>
    <div id="startOverlay" class="overlay">
      <h2>Ready to play?</h2>
      <button id="startBtn">Start Game</button>
    </div>
  </div>
  <div id="gameOverOverlay" class="overlay hidden game-over-overlay">
    <h2>Game Over</h2>
    <p>Score: <span id="finalScore">0</span></p>
    <button id="restartBtn">Play Again</button>
  </div>
  <div class="score-panel">
    <span>Score: <span id="score">0</span></span>
    <span>High: <span id="highScore">0</span></span>
  </div>
  <p class="controls"><kbd>↑</kbd><kbd>↓</kbd><kbd>←</kbd><kbd>→</kbd> or <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> to move</p>
  </div>

  <script>
    const canvas = document.getElementById('canvas');
    const ctx = canvas.getContext('2d');
    const gridSize = 20;
    const tileCount = canvas.width / gridSize;

    let snake = [{ x: 10, y: 10 }];
    let food = { x: 15, y: 15 };
    let dx = 0, dy = 0;
    let score = 0;
    let highScore = parseInt(localStorage.getItem('snakeHighScore') || '0');
    let gameLoop;
    let gameRunning = false;
    let countdownActive = false;
    let countdownInterval;

    document.getElementById('highScore').textContent = highScore;

    function drawCell(x, y, color) {
      ctx.fillStyle = color;
      ctx.fillRect(x * gridSize, y * gridSize, gridSize - 1, gridSize - 1);
    }

    function placeFood() {
      let ok;
      do {
        food.x = Math.floor(Math.random() * tileCount);
        food.y = Math.floor(Math.random() * tileCount);
        ok = !snake.some(s => s.x === food.x && s.y === food.y);
      } while (!ok);
    }

    function draw() {
      ctx.fillStyle = '#0f0f0f';
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      snake.forEach((seg, i) => {
        const color = i === 0 ? '#ff6600' : '#ff8533';
        drawCell(seg.x, seg.y, color);
      });

      drawCell(food.x, food.y, '#ffcc00');
    }

    function update() {
      if (dx === 0 && dy === 0) return;

      let head = { x: snake[0].x + dx, y: snake[0].y + dy };

      // Wrap around walls (toroidal)
      head.x = ((head.x % tileCount) + tileCount) % tileCount;
      head.y = ((head.y % tileCount) + tileCount) % tileCount;
      if (snake.some(s => s.x === head.x && s.y === head.y)) {
        endGame();
        return;
      }

      snake.unshift(head);

      if (head.x === food.x && head.y === food.y) {
        score++;
        document.getElementById('score').textContent = score;
        if (score > highScore) {
          highScore = score;
          document.getElementById('highScore').textContent = highScore;
          localStorage.setItem('snakeHighScore', highScore);
        }
        if (score === 5 && !countdownActive) startCountdown();
        placeFood();
      } else {
        snake.pop();
      }

      draw();
    }

    function startCountdown() {
      countdownActive = true;
      const gameContainer = document.getElementById('gameContainer');
      const banner = document.getElementById('countdownBanner');
      gameContainer.classList.add('shake');
      banner.classList.remove('hidden');

      let secondsLeft = 10;
      banner.textContent = secondsLeft;

      countdownInterval = setInterval(() => {
        secondsLeft--;
        banner.textContent = secondsLeft;
        if (secondsLeft <= 0) {
          clearInterval(countdownInterval);
          gameContainer.classList.remove('shake');
          banner.classList.add('hidden');
          endGame();
        }
      }, 1000);
    }

    function reset() {
      snake = [{ x: 10, y: 10 }];
      dx = 0; dy = 0;
      score = 0;
      countdownActive = false;
      document.getElementById('score').textContent = '0';
      placeFood();
      draw();
    }

    function endGame() {
      gameRunning = false;
      clearInterval(gameLoop);
      if (countdownInterval) {
        clearInterval(countdownInterval);
        countdownInterval = null;
      }
      countdownActive = false;
      document.getElementById('gameContainer').classList.remove('shake');
      document.getElementById('countdownBanner').classList.add('hidden');
      document.getElementById('finalScore').textContent = score;
      document.body.classList.add('dissolving');
      setTimeout(() => {
        document.getElementById('gameOverOverlay').classList.remove('hidden');
      }, 600);
    }

    function startGame() {
      document.body.classList.remove('dissolving');
      document.getElementById('startOverlay').classList.add('hidden');
      document.getElementById('gameOverOverlay').classList.add('hidden');
      reset();
      gameRunning = true;
      gameLoop = setInterval(update, 100);
    }

    document.getElementById('startBtn').addEventListener('click', startGame);
    document.getElementById('restartBtn').addEventListener('click', startGame);

    document.addEventListener('keydown', (e) => {
      if (!gameRunning && e.key !== 'Enter') return;
      switch (e.key) {
        case 'ArrowUp':
        case 'w':
        case 'W':
          if (dy !== 1) { dx = 0; dy = -1; } e.preventDefault(); break;
        case 'ArrowDown':
        case 's':
        case 'S':
          if (dy !== -1) { dx = 0; dy = 1; } e.preventDefault(); break;
        case 'ArrowLeft':
        case 'a':
        case 'A':
          if (dx !== 1) { dx = -1; dy = 0; } e.preventDefault(); break;
        case 'ArrowRight':
        case 'd':
        case 'D':
          if (dx !== -1) { dx = 1; dy = 0; } e.preventDefault(); break;
      }
    });

    draw();
  </script>
</body>
</html>
"""


class SnakeHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path == "/" or path == "/index.html":
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(SNAKE_HTML.encode())
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass


def open_browser():
    webbrowser.open("http://localhost:8000")


def main():
    server = HTTPServer(("localhost", 8000), SnakeHandler)
    print("Snake game running at http://localhost:8000")
    print("Press Ctrl+C to stop")
    threading.Timer(1, open_browser).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
        print("\nGame server stopped.")


if __name__ == "__main__":
    main()
