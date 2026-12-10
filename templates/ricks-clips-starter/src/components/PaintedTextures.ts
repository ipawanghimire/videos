import * as THREE from 'three';

function makeCanvasTexture(w: number, h: number, draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void, repeatX = 1, repeatY = 1): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const ctx = c.getContext('2d')!;
  draw(ctx, w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeatX, repeatY);
  tex.needsUpdate = true;
  return tex;
}

export function createWoodPlankTexture(base = '#7C5332', seam = '#2A1B12'): THREE.CanvasTexture {
  return makeCanvasTexture(512, 512, (ctx, w, h) => {
    ctx.fillStyle = base;
    ctx.fillRect(0, 0, w, h);
    const rows = 8;
    const rh = h / rows;
    for (let i = 0; i < rows; i++) {
      ctx.fillStyle = i % 2 === 0 ? 'rgba(255,235,200,0.06)' : 'rgba(20,10,5,0.08)';
      ctx.fillRect(0, i * rh, w, rh);
      ctx.strokeStyle = seam;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(0, i * rh);
      ctx.lineTo(w, i * rh);
      ctx.stroke();
      // Vertical plank joint
      const jx = ((i * 173 + 90) % (w - 80)) + 40;
      ctx.beginPath();
      ctx.moveTo(jx, i * rh);
      ctx.lineTo(jx, (i + 1) * rh);
      ctx.stroke();
    }
  }, 3, 3);
}

export function createConcentricRugTexture(): THREE.CanvasTexture {
  return makeCanvasTexture(512, 512, (ctx, w, h) => {
    const cx = w / 2;
    const cy = h / 2;
    const rings = ['#4A2C18', '#F2DFC1', '#6B3F21', '#EBD3AF', '#4A2C18', '#F2DFC1', '#7A4B2A'];
    for (let i = 0; i < rings.length; i++) {
      const r = (w * 0.49) * (1 - i / rings.length);
      ctx.fillStyle = rings[i];
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#241C1A';
      ctx.lineWidth = 5;
      ctx.stroke();
    }
  });
}

export function createOfficeGreenWallTexture(): THREE.CanvasTexture {
  return makeCanvasTexture(512, 512, (ctx, w, h) => {
    ctx.fillStyle = '#87B574';
    ctx.fillRect(0, 0, w, h);
    const cols = 8;
    const rows = 12;
    const cw = w / cols;
    const rh = h / rows;
    ctx.strokeStyle = 'rgba(36, 56, 32, 0.38)';
    ctx.lineWidth = 3;
    for (let r = 0; r < rows; r++) {
      const offset = (r % 2) * (cw * 0.5);
      for (let c = -1; c <= cols; c++) {
        ctx.fillStyle = (r + c) % 3 === 0 ? 'rgba(255,255,230,0.06)' : 'rgba(20,40,15,0.04)';
        ctx.fillRect(c * cw + offset, r * rh, cw, rh);
        ctx.strokeRect(c * cw + offset, r * rh, cw, rh);
      }
    }
  }, 2, 2);
}

export function createMarbleTileTexture(light = '#F1ECE1', dark = '#D8CFC0'): THREE.CanvasTexture {
  return makeCanvasTexture(512, 512, (ctx, w, h) => {
    const n = 4;
    const s = w / n;
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < n; c++) {
        ctx.fillStyle = (r + c) % 2 === 0 ? light : dark;
        ctx.fillRect(c * s, r * s, s, s);
        ctx.strokeStyle = 'rgba(36,28,26,0.35)';
        ctx.lineWidth = 4;
        ctx.strokeRect(c * s, r * s, s, s);
      }
    }
  }, 4, 4);
}

export function createDollarBillTexture(): THREE.CanvasTexture {
  return makeCanvasTexture(256, 128, (ctx, w, h) => {
    ctx.fillStyle = '#4ADE80';
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = '#14532D';
    ctx.lineWidth = 10;
    ctx.strokeRect(8, 8, w - 16, h - 16);
    ctx.fillStyle = '#DCFCE7';
    ctx.beginPath();
    ctx.ellipse(w / 2, h / 2, 42, 34, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#14532D';
    ctx.font = '900 48px system-ui';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('$', w / 2, h / 2 + 2);
  });
}

export function createCalendarTexture(month: string, day: string): THREE.CanvasTexture {
  return makeCanvasTexture(256, 300, (ctx, w, h) => {
    ctx.fillStyle = '#F8FAFC';
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#DC2626';
    ctx.fillRect(0, 0, w, 92);
    ctx.strokeStyle = '#241C1A';
    ctx.lineWidth = 12;
    ctx.strokeRect(6, 6, w - 12, h - 12);
    ctx.fillStyle = '#FFFFFF';
    ctx.font = '900 54px system-ui';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(month, w / 2, 50);
    ctx.fillStyle = '#1E293B';
    ctx.font = '900 116px system-ui';
    ctx.fillText(day, w / 2, 200);
  });
}

export function createWallClockTexture(): THREE.CanvasTexture {
  return makeCanvasTexture(256, 256, (ctx, w, h) => {
    const cx = w / 2;
    const cy = h / 2;
    ctx.fillStyle = '#B91C1C';
    ctx.beginPath();
    ctx.arc(cx, cy, 122, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#F8FAFC';
    ctx.strokeStyle = '#241C1A';
    ctx.lineWidth = 10;
    ctx.beginPath();
    ctx.arc(cx, cy, 102, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    // Hour ticks
    ctx.strokeStyle = '#1E293B';
    ctx.lineWidth = 6;
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a) * 78, cy + Math.sin(a) * 78);
      ctx.lineTo(cx + Math.cos(a) * 92, cy + Math.sin(a) * 92);
      ctx.stroke();
    }
    // Hands (5:00 quitting time!)
    ctx.lineCap = 'round';
    ctx.lineWidth = 9;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx, cy - 64);
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + 38, cy + 44);
    ctx.stroke();
    ctx.fillStyle = '#DC2626';
    ctx.beginPath();
    ctx.arc(cx, cy, 9, 0, Math.PI * 2);
    ctx.fill();
  });
}
