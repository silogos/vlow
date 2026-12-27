      const PATTERN = '%%PATTERN%%', INK = '%%INK%%', STRENGTH = %%STRENGTH%%;
      const g = document.getElementById('background-grid').getContext('2d'), W = %%W%%, H = %%H%%, CX = W / 2, CY = H / 2, FAR = Math.hypot(CX, CY) / 1101.5, CELL = 90, STEP = 18;
      /* every grid point shifts like water: a ripple from the centre + two slow waves */
      const point = (x, y, t) => {
        const dx = x - CX, dy = y - CY, r = Math.hypot(dx, dy) + 1, ring = 15 * Math.exp(-r / 1100) * Math.sin(r * 0.016 - t * 1.9);
        return [x + ring * dx / r + 7 * Math.sin(y * 0.011 + t * 0.9), y + ring * dy / r + 7 * Math.sin(x * 0.012 - t * 1.1)];
      };
      const line = (a, b) => {
        const fade = 1 - Math.hypot((a[0] + b[0]) / 2 - CX, (a[1] + b[1]) / 2 - CY) / (800 * FAR);
        if (fade <= 0) return;
        g.strokeStyle = 'rgba(' + INK + ',' + (STRENGTH * fade).toFixed(3) + ')';
        g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke();
      };
      const draw = (t) => {
        g.clearRect(0, 0, W, H); g.lineWidth = 2; g.lineCap = 'round';
        if (PATTERN === 'dots') {
          for (let x = 30; x < W; x += 60) for (let y = 30; y < H; y += 60) {
            const p = point(x, y, t), fade = 1 - Math.hypot(x - CX, y - CY) / (1100 * FAR);
            if (fade <= 0) continue;
            g.fillStyle = 'rgba(' + INK + ',' + (STRENGTH * fade).toFixed(3) + ')';
            g.beginPath(); g.arc(p[0], p[1], 3, 0, Math.PI * 2); g.fill();
          }
          return;
        }
        if (PATTERN === 'lines') {
          g.strokeStyle = 'rgba(' + INK + ',' + STRENGTH + ')';
          for (let y = (t * 6) % 64 - 64; y < H; y += 64) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
          return;
        }
        if (PATTERN === 'grid') {  /* engineering paper: thin small squares, stronger large ones, still */
          for (const [step, a, w] of [[30, 0.35, 1], [150, 1, 1.5]]) {
            g.strokeStyle = 'rgba(' + INK + ',' + (STRENGTH * a).toFixed(3) + ')'; g.lineWidth = w; g.beginPath();
            for (let x = CX % step; x < W; x += step) { g.moveTo(x, 0); g.lineTo(x, H); }
            for (let y = CY % step; y < H; y += step) { g.moveTo(0, y); g.lineTo(W, y); }
            g.stroke();
          }
          return;
        }
        if (PATTERN === 'plain') return;
        for (let x = 45; x < W; x += CELL) for (let y = 0; y < H; y += STEP) line(point(x, y, t), point(x, y + STEP, t));
        for (let y = 45; y < H; y += CELL) for (let x = 0; x < W; x += STEP) line(point(x, y, t), point(x + STEP, y, t));
      };
