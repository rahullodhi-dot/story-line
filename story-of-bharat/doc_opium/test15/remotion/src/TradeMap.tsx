import React, {useMemo} from 'react';
import {AbsoluteFill, interpolate, Easing, useCurrentFrame} from 'remotion';
import {geoMercator, geoPath} from 'd3-geo';
import {feature} from 'topojson-client';
// eslint-disable-next-line @typescript-eslint/no-var-requires
const world = require('world-atlas/countries-50m.json');

const INK = '#4a2e1a';
const ROUTE: [number, number][] = [
  [85.14, 25.6], [86.5, 25.3], [87.4, 25.2], [88.1, 24.3], [88.36, 22.57], [88.6, 21.4], [89.6, 20.2],
  [92, 15.5], [95.3, 8], [97.8, 5.8], [100.3, 3.2], [103.6, 1.25], [105.6, 3.5], [108.6, 9.5],
  [111.5, 15.5], [113.2, 20.5], [114.17, 22.28],
];
const CITIES = [
  {n: 'PATNA', p: [85.14, 25.6], dx: -150, dy: -18},
  {n: 'CALCUTTA', p: [88.36, 22.57], dx: 18, dy: 8},
  {n: 'CANTON', p: [113.26, 23.13], dx: -160, dy: -16},
  {n: 'HONG KONG', p: [114.17, 22.28], dx: 18, dy: 28},
];

const ease = (f: number, a: number, b: number) =>
  interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});

export const TradeMap: React.FC = () => {
  const f = useCurrentFrame();
  const countries = useMemo(() => (feature(world, world.objects.countries) as any).features, []);
  const zoom = ease(f, 30, 110);
  const s = 9000 * Math.pow(1960 / 9000, zoom);
  const cx = interpolate(zoom, [0, 1], [86.8, 100]);
  const cy = interpolate(zoom, [0, 1], [24.3, 13.5]);
  const proj = geoMercator().scale(s).center([cx, cy]).translate([960, 540]);
  const path = geoPath(proj);
  const pts = ROUTE.map((p) => proj(p) as [number, number]);
  const routeD = 'M' + pts.map((p) => p.join(',')).join('L');
  // length for draw-on
  let L = 0;
  for (let i = 1; i < pts.length; i++) L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
  const draw = ease(f, 8, 135);
  // ship position along route
  let target = draw * L, ship = pts[0], ang = 0;
  for (let i = 1; i < pts.length; i++) {
    const seg = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    if (target <= seg) {
      const k = seg ? target / seg : 0;
      ship = [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k];
      ang = Math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0]);
      break;
    }
    target -= seg;
    ship = pts[i];
  }
  const label = (name: string) => ({IN: 'INDIA', CN: 'CHINA'} as any)[name];
  const hl = (n: string) => n === 'India' || n === 'China';
  return (
    <AbsoluteFill style={{background: '#cbd5c8'}}>
      <svg width={1920} height={1080}>
        <defs>
          <filter id="paper">
            <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="4" />
            <feColorMatrix values="0 0 0 0 0.35  0 0 0 0 0.25  0 0 0 0 0.15  0 0 0 0.10 0" />
            <feComposite in2="SourceGraphic" operator="in" />
          </filter>
          <radialGradient id="vig" cx="50%" cy="50%" r="75%">
            <stop offset="60%" stopColor="#000" stopOpacity="0" />
            <stop offset="100%" stopColor="#2a1a0a" stopOpacity="0.45" />
          </radialGradient>
        </defs>
        {countries.map((c: any, i: number) => (
          <path key={i} d={path(c) || ''} fill={hl(c.properties.name) ? '#e6cf9c' : '#efe2c2'}
            stroke={INK} strokeOpacity={0.55} strokeWidth={1.4} />
        ))}
        {/* sea lane */}
        <path d={routeD} fill="none" stroke="#a5281e" strokeWidth={6} strokeLinecap="round"
          strokeDasharray={`${L}`} strokeDashoffset={L * (1 - draw)} />
        <path d={routeD} fill="none" stroke="#f6ecd6" strokeWidth={2} strokeDasharray="10 14"
          strokeDashoffset={L * (1 - draw)} opacity={0.8} />
        {CITIES.map((c, i) => {
          const [x, y] = proj(c.p as [number, number]) as [number, number];
          const a = i < 2 ? 1 : ease(f, 100 + i * 8, 115 + i * 8);
          return (
            <g key={c.n} opacity={a}>
              <circle cx={x} cy={y} r={9} fill="#a5281e" stroke={INK} strokeWidth={2} />
              <text x={x + c.dx} y={y + c.dy} fontFamily="Georgia, serif" fontSize={34} fontWeight={700}
                fill={INK} letterSpacing={3}>{c.n}</text>
            </g>
          );
        })}
        {[['INDIA', [79, 21]], ['CHINA', [104, 27]], ['BAY OF BENGAL', [88.5, 15]], ['SOUTH CHINA SEA', [113, 12]]].map(([t, p]: any) => {
          const [x, y] = proj(p) as [number, number];
          return <text key={t} x={x} y={y} textAnchor="middle" fontFamily="Georgia, serif" fontStyle="italic"
            fontSize={t.length > 6 ? 30 : 52} fill="#7a4a28" opacity={0.85 * zoom} letterSpacing={6}>{t}</text>;
        })}
        {/* ship */}
        <g transform={`translate(${ship[0]},${ship[1]}) rotate(${(ang * 180) / Math.PI}) scale(1.6)`} opacity={draw > 0.01 ? 1 : 0}>
          <path d="M-22,-8 L18,-8 L28,0 L18,8 L-22,8 Z" fill={INK} />
          <path d="M-6,-8 L-6,-34 L12,-12 Z" fill="#f6ecd6" stroke={INK} strokeWidth={2} />
        </g>
        <rect width={1920} height={1080} filter="url(#paper)" />
        <rect width={1920} height={1080} fill="url(#vig)" />
        <g opacity={ease(f, 0, 12)}>
          <rect x={60} y={940} width={520} height={86} fill="#f3e7cc" stroke={INK} strokeWidth={3} />
          <text x={90} y={998} fontFamily="Georgia, serif" fontSize={40} fontWeight={700} fill={INK}>The opium route, 1830s</text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};
