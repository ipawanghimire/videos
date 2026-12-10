import React, { useMemo } from 'react';
import * as THREE from 'three';

export type BeanExpression =
  | 'shocked_gasp'
  | 'sleepy_bored'
  | 'smug_happy'
  | 'purple_rage'
  | 'blue_panic'
  | 'neutral_focused'
  | 'xray_trance';

export type BeanOutfit =
  | 'casual_blue'
  | 'rich_hero'
  | 'rich_chain_only'
  | 'office_hero'
  | 'boss_suit'
  | 'xray_cyan';

export type BeanPose =
  | 'hold_phone'
  | 'slumped'
  | 'celebrate'
  | 'toss_lanyard'
  | 'angry_fists'
  | 'running'
  | 'sit_bored';

export type BeanLighting =
  | 'bulb_top'
  | 'green_phone'
  | 'moon_cool'
  | 'sun_left'
  | 'office_warm'
  | 'xray_glow';

export interface RickBeanProps {
  position?: [number, number, number];
  rotation?: [number, number, number];
  scale?: number;
  expression: BeanExpression;
  outfit: BeanOutfit;
  pose: BeanPose;
  lighting: BeanLighting;
  phase?: number; // deterministic animation phase (seconds or frame-based)
  flipX?: boolean;
  headTilt?: number;
  sweatDrop?: boolean;
  renderOrder?: number;
}

const INK = '#241C1A';

function drawRickBeanCanvas(
  canvas: HTMLCanvasElement,
  opts: {
    expression: BeanExpression;
    outfit: BeanOutfit;
    pose: BeanPose;
    lighting: BeanLighting;
    phase: number;
    headTilt: number;
    sweatDrop: boolean;
  }
) {
  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const W = canvas.width; // 768
  const H = canvas.height; // 1024
  ctx.clearRect(0, 0, W, H);

  const cx = W * 0.5;
  const { expression, outfit, pose, lighting, phase, headTilt, sweatDrop } = opts;
  const isXray = outfit === 'xray_cyan';
  const isPurple = expression === 'purple_rage';
  const isBluePanic = expression === 'blue_panic';

  const bob = Math.sin(phase * 3.5) * 6;
  const runCycle = pose === 'running' ? Math.sin(phase * 14) : 0;
  const runBob = pose === 'running' ? Math.abs(Math.sin(phase * 14)) * -18 : 0;

  const hipY = pose === 'sit_bored' || pose === 'slumped' ? 760 : 730 + runBob;
  const torsoTopY = hipY - 255;
  const headCy = torsoTopY - 122 + bob * 0.7;
  const headRx = 148;
  const headRy = 132;

  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  // --- 1. LEGS (drawn behind torso) ---
  ctx.strokeStyle = isXray ? '#38BDF8' : INK;
  ctx.lineWidth = 22;

  if (pose === 'running') {
    const stride = runCycle * 95;
    const liftL = Math.max(0, -runCycle) * 45;
    const liftR = Math.max(0, runCycle) * 45;
    // Left leg
    ctx.beginPath();
    ctx.moveTo(cx - 42, hipY - 10);
    ctx.quadraticCurveTo(cx - 42 - stride * 0.55, hipY + 95 - liftL, cx - 42 - stride, hipY + 185 - liftL);
    ctx.lineTo(cx - 12 - stride, hipY + 195 - liftL);
    ctx.stroke();
    // Right leg
    ctx.beginPath();
    ctx.moveTo(cx + 42, hipY - 10);
    ctx.quadraticCurveTo(cx + 42 + stride * 0.55, hipY + 95 - liftR, cx + 42 + stride, hipY + 185 - liftR);
    ctx.lineTo(cx + 72 + stride, hipY + 195 - liftR);
    ctx.stroke();
  } else if (pose === 'sit_bored' || pose === 'slumped') {
    // Seated dangling legs with bent-L feet
    ctx.beginPath();
    ctx.moveTo(cx - 50, hipY - 10);
    ctx.lineTo(cx - 64, hipY + 145);
    ctx.lineTo(cx - 95, hipY + 165);
    ctx.moveTo(cx + 50, hipY - 10);
    ctx.lineTo(cx + 64, hipY + 145);
    ctx.lineTo(cx + 95, hipY + 165);
    ctx.stroke();
  } else {
    // Standing slightly bent expressive legs
    const sway = Math.sin(phase * 2.5) * 6;
    ctx.beginPath();
    ctx.moveTo(cx - 45, hipY - 10);
    ctx.quadraticCurveTo(cx - 58 + sway, hipY + 95, cx - 50, hipY + 215);
    ctx.lineTo(cx - 86, hipY + 225);
    ctx.moveTo(cx + 45, hipY - 10);
    ctx.quadraticCurveTo(cx + 58 + sway, hipY + 95, cx + 52, hipY + 215);
    ctx.lineTo(cx + 88, hipY + 225);
    ctx.stroke();
  }

  // --- 2. TORSO (Soft Capsule / Jellybean) ---
  const drawTorsoPath = () => {
    ctx.beginPath();
    ctx.moveTo(cx - 92, torsoTopY + 35);
    ctx.quadraticCurveTo(cx, torsoTopY - 22, cx + 92, torsoTopY + 35);
    ctx.quadraticCurveTo(cx + 120, torsoTopY + 150, cx + 104, hipY - 16);
    ctx.quadraticCurveTo(cx, hipY + 24, cx - 104, hipY - 16);
    ctx.quadraticCurveTo(cx - 120, torsoTopY + 150, cx - 92, torsoTopY + 35);
    ctx.closePath();
  };

  drawTorsoPath();
  if (isXray) {
    const grad = ctx.createRadialGradient(cx, torsoTopY + 110, 20, cx, torsoTopY + 110, 170);
    grad.addColorStop(0, 'rgba(56, 189, 248, 0.58)');
    grad.addColorStop(1, 'rgba(14, 116, 144, 0.25)');
    ctx.fillStyle = grad;
    ctx.fill();
    ctx.strokeStyle = '#7DD3FC';
    ctx.lineWidth = 10;
    ctx.stroke();
  } else {
    const baseColor =
      outfit === 'boss_suit'
        ? '#2A2938'
        : outfit === 'rich_hero' || outfit === 'rich_chain_only'
          ? '#1E5AA8'
          : outfit === 'office_hero'
            ? '#3B82C4'
            : '#2F6DB5';

    ctx.fillStyle = baseColor;
    ctx.fill();

    // Directional torso shading clipped inside torso
    ctx.save();
    drawTorsoPath();
    ctx.clip();

    // Bottom ambient shadow band (signature Ricks Clips tactile shading)
    const bGrad = ctx.createLinearGradient(cx, hipY - 75, cx, hipY + 25);
    bGrad.addColorStop(0, 'rgba(0,0,0,0)');
    bGrad.addColorStop(1, 'rgba(18,16,28,0.42)');
    ctx.fillStyle = bGrad;
    ctx.fillRect(cx - 140, hipY - 80, 280, 120);

    // Side directional light
    if (lighting === 'sun_left' || lighting === 'bulb_top' || lighting === 'office_warm') {
      const sGrad = ctx.createLinearGradient(cx - 110, torsoTopY, cx + 110, torsoTopY);
      sGrad.addColorStop(0, 'rgba(255,240,200,0.22)');
      sGrad.addColorStop(0.55, 'rgba(255,255,255,0)');
      sGrad.addColorStop(1, 'rgba(20,18,35,0.28)');
      ctx.fillStyle = sGrad;
      ctx.fillRect(cx - 130, torsoTopY - 30, 260, 320);
    } else if (lighting === 'green_phone') {
      const gGrad = ctx.createRadialGradient(cx + 45, torsoTopY + 120, 10, cx + 45, torsoTopY + 120, 180);
      gGrad.addColorStop(0, 'rgba(74, 222, 128, 0.35)');
      gGrad.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = gGrad;
      ctx.fillRect(cx - 130, torsoTopY - 30, 260, 320);
    }

    // Outfit iconic details
    if (outfit === 'boss_suit') {
      // Crisp white shirt V + red tie
      ctx.fillStyle = '#F5F3EE';
      ctx.beginPath();
      ctx.moveTo(cx - 38, torsoTopY + 10);
      ctx.lineTo(cx + 38, torsoTopY + 10);
      ctx.lineTo(cx, torsoTopY + 125);
      ctx.closePath();
      ctx.fill();
      ctx.fillStyle = '#DC2626';
      ctx.beginPath();
      ctx.moveTo(cx - 12, torsoTopY + 20);
      ctx.lineTo(cx + 12, torsoTopY + 20);
      ctx.lineTo(cx + 16, torsoTopY + 115);
      ctx.lineTo(cx, torsoTopY + 145);
      ctx.lineTo(cx - 16, torsoTopY + 115);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = INK;
      ctx.lineWidth = 6;
      ctx.stroke();
    } else if (outfit === 'office_hero') {
      // White collar + dark blue tie + ID badge
      ctx.fillStyle = '#F8FAFC';
      ctx.beginPath();
      ctx.moveTo(cx - 34, torsoTopY + 12);
      ctx.lineTo(cx + 34, torsoTopY + 12);
      ctx.lineTo(cx, torsoTopY + 70);
      ctx.closePath();
      ctx.fill();
      ctx.fillStyle = '#1E3A8A';
      ctx.fillRect(cx - 9, torsoTopY + 28, 18, 95);
      // Lanyard badge
      ctx.fillStyle = '#E2E8F0';
      ctx.strokeStyle = INK;
      ctx.lineWidth = 5;
      ctx.fillRect(cx - 24, torsoTopY + 135, 48, 34);
      ctx.strokeRect(cx - 24, torsoTopY + 135, 48, 34);
    } else if (outfit === 'rich_hero' || outfit === 'rich_chain_only') {
      // Chunky gleaming gold chain!
      ctx.strokeStyle = '#FACC15';
      ctx.lineWidth = 14;
      ctx.beginPath();
      ctx.arc(cx, torsoTopY + 20, 62, 0.25 * Math.PI, 0.75 * Math.PI);
      ctx.stroke();
      ctx.strokeStyle = '#A16207';
      ctx.lineWidth = 4;
      ctx.stroke();
      // Gold dollar medallion
      ctx.fillStyle = '#FDE047';
      ctx.strokeStyle = INK;
      ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.arc(cx, torsoTopY + 95, 22, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = '#854D0E';
      ctx.font = '900 28px system-ui';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('$', cx, torsoTopY + 97);
    }
    ctx.restore();

    // Outer torso ink outline
    drawTorsoPath();
    ctx.strokeStyle = INK;
    ctx.lineWidth = 18;
    ctx.stroke();
  }

  // --- 3. ARMS (Uniform dark stick arms + signature round ball hands!) ---
  const drawArm = (x0: number, y0: number, cpx: number, cpy: number, x1: number, y1: number) => {
    ctx.strokeStyle = isXray ? '#38BDF8' : INK;
    ctx.lineWidth = 20;
    ctx.beginPath();
    ctx.moveTo(x0, y0);
    ctx.quadraticCurveTo(cpx, cpy, x1, y1);
    ctx.stroke();
    // Signature round ball hand
    ctx.fillStyle = isXray ? '#7DD3FC' : INK;
    ctx.beginPath();
    ctx.arc(x1, y1, 18, 0, Math.PI * 2);
    ctx.fill();
  };

  const shY = torsoTopY + 62;
  if (pose === 'hold_phone') {
    drawArm(cx - 96, shY, cx - 145, shY + 85, cx - 72, shY + 125);
    drawArm(cx + 96, shY, cx + 150, shY + 70, cx + 82, shY + 110);
    // Glowing green smartphone held in front!
    ctx.save();
    ctx.translate(cx + 6, shY + 108);
    ctx.rotate(-0.08);
    ctx.fillStyle = '#1E293B';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 9;
    ctx.beginPath();
    ctx.roundRect(-54, -84, 108, 168, 16);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#4ADE80';
    ctx.beginPath();
    ctx.roundRect(-42, -68, 84, 134, 8);
    ctx.fill();
    ctx.fillStyle = '#052E16';
    ctx.font = '900 22px system-ui';
    ctx.textAlign = 'center';
    ctx.fillText('$100M', 0, 8);
    ctx.restore();
  } else if (pose === 'celebrate') {
    const wave = Math.sin(phase * 7) * 22;
    drawArm(cx - 96, shY, cx - 180, shY - 35, cx - 175, shY - 125 + wave);
    drawArm(cx + 96, shY, cx + 180, shY - 35, cx + 175, shY - 125 - wave);
  } else if (pose === 'toss_lanyard') {
    drawArm(cx - 96, shY, cx - 165, shY + 45, cx - 135, shY + 125);
    drawArm(cx + 96, shY, cx + 170, shY - 25, cx + 195, shY - 95);
  } else if (pose === 'angry_fists') {
    const shake = Math.sin(phase * 28) * 10;
    drawArm(cx - 96, shY, cx - 190, shY + 35, cx - 155 + shake, shY + 105);
    drawArm(cx + 96, shY, cx + 190, shY + 35, cx + 155 - shake, shY + 105);
  } else if (pose === 'running') {
    const swing = runCycle * 85;
    drawArm(cx - 96, shY, cx - 145, shY + 55, cx - 115 + swing, shY + 115 - Math.abs(swing) * 0.35);
    drawArm(cx + 96, shY, cx + 145, shY + 55, cx + 115 - swing, shY + 115 - Math.abs(swing) * 0.35);
  } else {
    // sit_bored / slumped
    drawArm(cx - 96, shY, cx - 140, shY + 95, cx - 112, shY + 175);
    drawArm(cx + 96, shY, cx + 140, shY + 95, cx + 112, shY + 175);
  }

  // --- 4. HEAD (Squashed Ivory Oval + Directional Lighting + Hair/Hat + Expression!) ---
  ctx.save();
  ctx.translate(cx, headCy);
  const tilt = headTilt + Math.sin(phase * 2.4) * 0.03 + (isPurple ? Math.sin(phase * 35) * 0.04 : 0);
  ctx.rotate(tilt);

  // Purple-rage cartoon steam clouds shooting out both sides of head (clean fluffy outer stroke!)
  if (isPurple) {
    const puff = (phase * 4) % 1;
    for (const dir of [-1, 1]) {
      ctx.save();
      const sx = dir * (headRx + 42 + puff * 28);
      const sy = -36 - puff * 24;
      const s = 0.95 + puff * 0.22;
      const blobs: Array<[number, number, number]> = [
        [sx, sy, 24 * s],
        [sx + dir * 22 * s, sy - 14 * s, 28 * s],
        [sx + dir * 18 * s, sy + 12 * s, 20 * s],
      ];
      // Outer dark silhouette first
      ctx.fillStyle = INK;
      for (const [bx, by, br] of blobs) {
        ctx.beginPath();
        ctx.arc(bx, by, br + 7, 0, Math.PI * 2);
        ctx.fill();
      }
      // Clean white fluffy fill on top (zero messy inner overlapping strokes!)
      ctx.fillStyle = '#F8FAFC';
      for (const [bx, by, br] of blobs) {
        ctx.beginPath();
        ctx.arc(bx, by, br, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
  }

  // Head shape
  ctx.beginPath();
  ctx.ellipse(0, 0, headRx, headRy, 0, 0, Math.PI * 2);
  if (isXray) {
    const xGrad = ctx.createRadialGradient(0, -15, 18, 0, 0, headRx);
    xGrad.addColorStop(0, 'rgba(56, 189, 248, 0.55)');
    xGrad.addColorStop(1, 'rgba(14, 116, 144, 0.22)');
    ctx.fillStyle = xGrad;
    ctx.fill();
  } else {
    ctx.fillStyle = isPurple ? '#8B5CF6' : isBluePanic ? '#BFDBFE' : '#F6F4EF';
    ctx.fill();

    // Directional scene lighting shading inside the head oval!
    ctx.save();
    ctx.beginPath();
    ctx.ellipse(0, 0, headRx, headRy, 0, 0, Math.PI * 2);
    ctx.clip();

    if (lighting === 'bulb_top') {
      const grad = ctx.createRadialGradient(0, -90, 20, 0, 35, headRx * 1.25);
      grad.addColorStop(0, 'rgba(255, 244, 214, 0.35)');
      grad.addColorStop(0.65, 'rgba(0,0,0,0)');
      grad.addColorStop(1, 'rgba(55, 38, 30, 0.34)');
      ctx.fillStyle = grad;
      ctx.fillRect(-headRx, -headRy, headRx * 2, headRy * 2);
    } else if (lighting === 'green_phone') {
      const grad = ctx.createRadialGradient(10, 95, 10, 0, 60, headRx * 1.3);
      grad.addColorStop(0, 'rgba(74, 222, 128, 0.45)');
      grad.addColorStop(0.55, 'rgba(74, 222, 128, 0.08)');
      grad.addColorStop(1, 'rgba(15, 23, 42, 0.38)');
      ctx.fillStyle = grad;
      ctx.fillRect(-headRx, -headRy, headRx * 2, headRy * 2);
    } else if (lighting === 'moon_cool') {
      const grad = ctx.createLinearGradient(-headRx, -headRy, headRx, headRy);
      grad.addColorStop(0, 'rgba(147, 197, 253, 0.24)');
      grad.addColorStop(1, 'rgba(30, 41, 82, 0.38)');
      ctx.fillStyle = grad;
      ctx.fillRect(-headRx, -headRy, headRx * 2, headRy * 2);
    } else {
      // Sunlit / office: soft bottom chin ambient occlusion crescent
      const grad = ctx.createRadialGradient(-35, -45, 35, 0, 15, headRx * 1.15);
      grad.addColorStop(0, 'rgba(255, 252, 240, 0.2)');
      grad.addColorStop(0.7, 'rgba(0,0,0,0)');
      grad.addColorStop(1, 'rgba(95, 100, 130, 0.26)');
      ctx.fillStyle = grad;
      ctx.fillRect(-headRx, -headRy, headRx * 2, headRy * 2);
    }

    // Hair cap clipped inside head oval (except X-ray!)
    if (!isXray) {
      ctx.fillStyle = outfit === 'boss_suit' ? '#64748B' : '#5C3A21';
      ctx.beginPath();
      ctx.ellipse(0, -headRy * 0.72, headRx * 1.05, headRy * 0.56, 0, 0, Math.PI * 2);
      ctx.fill();
      // Subtle hair part & highlight
      ctx.strokeStyle = INK;
      ctx.lineWidth = 8;
      ctx.beginPath();
      ctx.moveTo(-headRx, -56);
      ctx.quadraticCurveTo(0, -82, headRx, -52);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(18, -130);
      ctx.lineTo(14, -76);
      ctx.stroke();
    }
    ctx.restore();
  }

  // Head outer ink border
  ctx.beginPath();
  ctx.ellipse(0, 0, headRx, headRy, 0, 0, Math.PI * 2);
  ctx.strokeStyle = isXray ? '#7DD3FC' : INK;
  ctx.lineWidth = isXray ? 10 : 20;
  ctx.stroke();

  // --- 5. X-RAY PINK BRAIN + YELLOW NERVE LIGHTNING BOLT (Signature PL-Yro2meY4 look!) ---
  if (isXray) {
    // Glowing pink brain
    ctx.save();
    ctx.fillStyle = '#F472B6';
    ctx.strokeStyle = '#9D174D';
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.ellipse(-18, -22, 46, 36, -0.15, 0, Math.PI * 2);
    ctx.ellipse(22, -20, 44, 34, 0.15, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    // Brain squiggles
    ctx.beginPath();
    ctx.arc(-20, -24, 16, 0.2, 3.8);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(20, -22, 16, -0.5, 2.8);
    ctx.stroke();

    // Electric yellow dopamine pulse bolt down spine
    const pulseAlpha = 0.65 + 0.35 * Math.sin(phase * 12);
    ctx.strokeStyle = `rgba(253, 224, 71, ${pulseAlpha})`;
    ctx.lineWidth = 11;
    ctx.beginPath();
    ctx.moveTo(0, 12);
    ctx.lineTo(-14, 75);
    ctx.lineTo(16, 130);
    ctx.lineTo(-10, 210);
    ctx.lineTo(10, 275);
    ctx.stroke();
    ctx.restore();
  }

  // --- 6. FACIAL EXPRESSIONS (Upper-middle 40% of head for maximum Ricks Clips charm!) ---
  if (!isXray) {
    ctx.fillStyle = INK;
    ctx.strokeStyle = INK;

    if (expression === 'shocked_gasp' || expression === 'blue_panic') {
      // Wide hollow white O-rings with tiny pupils
      for (const ex of [-44, 44]) {
        ctx.fillStyle = '#FFFFFF';
        ctx.lineWidth = 8;
        ctx.beginPath();
        ctx.arc(ex, -10, 24, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = INK;
        ctx.beginPath();
        ctx.arc(ex, -10, 7, 0, Math.PI * 2);
        ctx.fill();
      }
      // Raised worried brows
      ctx.lineWidth = 9;
      ctx.beginPath();
      ctx.moveTo(-66, -46);
      ctx.quadraticCurveTo(-44, -60, -24, -44);
      ctx.moveTo(24, -44);
      ctx.quadraticCurveTo(44, -60, 66, -46);
      ctx.stroke();
      // Open gasp / wavy mouth
      ctx.beginPath();
      if (expression === 'shocked_gasp') {
        ctx.ellipse(0, 44, 22, 16, 0, 0, Math.PI * 2);
        ctx.fill();
      } else {
        ctx.moveTo(-34, 48);
        ctx.quadraticCurveTo(-16, 36, 0, 48);
        ctx.quadraticCurveTo(16, 60, 34, 48);
        ctx.stroke();
      }
    } else if (expression === 'smug_happy') {
      // Arched happy ^ ^ eyes + confident grin
      ctx.lineWidth = 10;
      ctx.beginPath();
      ctx.arc(-42, -4, 20, Math.PI * 1.1, Math.PI * 1.9);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(42, -4, 20, Math.PI * 1.1, Math.PI * 1.9);
      ctx.stroke();
      // Wide smile
      ctx.beginPath();
      ctx.arc(0, 26, 34, 0.12 * Math.PI, 0.88 * Math.PI);
      ctx.stroke();
    } else if (expression === 'purple_rage') {
      // Slanted angry V-brows + fierce dot eyes + signature white tooth-grid grin!
      ctx.lineWidth = 11;
      ctx.beginPath();
      ctx.moveTo(-68, -32);
      ctx.lineTo(-18, -14);
      ctx.moveTo(68, -32);
      ctx.lineTo(18, -14);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(-40, -2, 11, 0, Math.PI * 2);
      ctx.arc(40, -2, 11, 0, Math.PI * 2);
      ctx.fill();
      // Gritted tooth-grid rectangle
      ctx.fillStyle = '#FFFFFF';
      ctx.strokeStyle = INK;
      ctx.lineWidth = 7;
      ctx.beginPath();
      ctx.roundRect(-48, 28, 96, 38, 12);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(-46, 47);
      ctx.lineTo(46, 47);
      for (const gx of [-22, 0, 22]) {
        ctx.moveTo(gx, 30);
        ctx.lineTo(gx, 64);
      }
      ctx.stroke();
    } else if (expression === 'sleepy_bored') {
      // Heavy horizontal half-lids + flat tired mouth
      ctx.lineWidth = 9;
      for (const ex of [-40, 40]) {
        ctx.beginPath();
        ctx.arc(ex, -4, 11, 0, Math.PI);
        ctx.fill();
        ctx.beginPath();
        ctx.moveTo(ex - 26, -6);
        ctx.lineTo(ex + 26, -6);
        ctx.stroke();
      }
      ctx.beginPath();
      ctx.moveTo(-22, 46);
      ctx.quadraticCurveTo(0, 40, 22, 46);
      ctx.stroke();
    } else {
      // neutral_focused
      ctx.beginPath();
      ctx.ellipse(-38, -8, 11, 14, 0, 0, Math.PI * 2);
      ctx.ellipse(38, -8, 11, 14, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.lineWidth = 9;
      ctx.beginPath();
      ctx.moveTo(-58, -34);
      ctx.lineTo(-22, -30);
      ctx.moveTo(22, -30);
      ctx.lineTo(58, -34);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(-24, 42);
      ctx.quadraticCurveTo(0, 48, 24, 42);
      ctx.stroke();
    }

    // Cool rich-hero sunglasses!
    if (outfit === 'rich_hero') {
      ctx.fillStyle = '#0F172A';
      ctx.strokeStyle = '#FACC15';
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.roundRect(-84, -30, 72, 42, 10);
      ctx.roundRect(12, -30, 72, 42, 10);
      ctx.fill();
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(-12, -14);
      ctx.lineTo(12, -14);
      ctx.stroke();
      // Lens shine slash
      ctx.strokeStyle = 'rgba(255,255,255,0.45)';
      ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.moveTo(-66, -20);
      ctx.lineTo(-50, 2);
      ctx.moveTo(30, -20);
      ctx.lineTo(46, 2);
      ctx.stroke();
    }

    // Comic sweat drop accent
    if (sweatDrop) {
      ctx.fillStyle = '#BAE6FD';
      ctx.strokeStyle = INK;
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.moveTo(96, -54);
      ctx.quadraticCurveTo(116, -20, 96, -8);
      ctx.quadraticCurveTo(76, -20, 96, -54);
      ctx.fill();
      ctx.stroke();
    }
  }

  ctx.restore(); // end head
  ctx.restore(); // end root
}

export const RickBean: React.FC<RickBeanProps> = ({
  position = [0, 0, 0],
  rotation = [0, 0, 0],
  scale = 1,
  expression,
  outfit,
  pose,
  lighting,
  phase = 0,
  flipX = false,
  headTilt = 0,
  sweatDrop = false,
  renderOrder = 2,
}) => {
  const texture = useMemo(() => {
    const canvas = document.createElement('canvas');
    canvas.width = 768;
    canvas.height = 1024;
    drawRickBeanCanvas(canvas, {
      expression,
      outfit,
      pose,
      lighting,
      phase,
      headTilt,
      sweatDrop,
    });
    const tex = new THREE.CanvasTexture(canvas);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.needsUpdate = true;
    return tex;
  }, [expression, outfit, pose, lighting, phase, headTilt, sweatDrop]);

  React.useEffect(() => {
    return () => texture.dispose();
  }, [texture]);

  return (
    <group position={position} rotation={rotation}>
      {/* Character 2D billboard card */}
      <mesh
        position={[0, 1.32 * scale, 0]}
        scale={[flipX ? -scale : scale, scale, 1]}
        renderOrder={renderOrder}
      >
        <planeGeometry args={[2.0, 2.66]} />
        <meshBasicMaterial
          map={texture}
          transparent
          alphaTest={0.05}
          side={THREE.DoubleSide}
          toneMapped={false}
        />
      </mesh>
    </group>
  );
};
