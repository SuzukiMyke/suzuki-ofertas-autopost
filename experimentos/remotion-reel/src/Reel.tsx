import React from 'react';
import {AbsoluteFill, Img, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export type Item = {foto: string; nome: string; preco: string; fala: string};
export type Props = {gancho: string; itens: Item[]; fecho: string};
const FPS = 30, G = 75, P = 135, F = 90;   // gancho 2,5s; produto 4,5s; fecho 3s
export const duracao = (p: Props) => G + p.itens.length * P + F;
const AZUL = '#012D6B', VIVO = '#034EE7', AMARELO = '#FEC618';
const fonte = 'Inter, Arial, sans-serif';

const Fundo: React.FC<{foto: string; dur: number}> = ({foto, dur}) => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, dur], [1.0, 1.18]);       // zoom lento
  const z2 = interpolate(f, [0, dur], [1.25, 1.1]);
  return (<AbsoluteFill style={{background: AZUL}}>
    <AbsoluteFill style={{overflow: 'hidden', filter: 'blur(40px) brightness(.7)'}}>
      <Img src={staticFile(foto)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z2})`}} />
    </AbsoluteFill>
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
      <Img src={staticFile(foto)} style={{width: 960, height: 1200, objectFit: 'cover', borderRadius: 40, transform: `scale(${z})`}} />
    </AbsoluteFill>
  </AbsoluteFill>);
};

const Legenda: React.FC<{texto: string}> = ({texto}) => {      // palavra por palavra
  const f = useCurrentFrame();
  const palavras = texto.split(' ');
  const i = Math.min(palavras.length - 1, Math.floor(f / 8));
  const pop = interpolate(f % 8, [0, 3], [0.85, 1], {extrapolateRight: 'clamp'});
  return (<AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 300}}>
    <div style={{fontFamily: fonte, fontWeight: 900, fontSize: 96, color: 'white', textAlign: 'center', padding: '0 60px',
      textShadow: '0 6px 18px rgba(0,0,0,.8)', WebkitTextStroke: '3px ' + AZUL, transform: `scale(${pop})`}}>
      {palavras[i]}
    </div></AbsoluteFill>);
};

const Produto: React.FC<{item: Item; i: number; n: number}> = ({item, i, n}) => {
  const f = useCurrentFrame();
  const entra = interpolate(f, [0, 10], [0, 1], {extrapolateRight: 'clamp'});
  return (<AbsoluteFill>
    <Fundo foto={item.foto} dur={P} />
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 150, opacity: entra}}>
      <div style={{fontFamily: fonte, fontWeight: 900, fontSize: 56, color: AZUL, background: 'rgba(255,255,255,.93)',
        border: `6px solid ${AZUL}`, borderRadius: 56, padding: '18px 44px'}}>{item.nome}</div>
      <div style={{marginTop: 20, fontFamily: fonte, fontWeight: 900, fontSize: 34, color: 'white', background: 'rgba(1,30,80,.85)',
        borderRadius: 34, padding: '8px 28px'}}>{i + 1} / {n}</div>
    </AbsoluteFill>
    <AbsoluteFill style={{alignItems: 'flex-end', justifyContent: 'flex-end', padding: 56, paddingBottom: 150}}>
      <div style={{fontFamily: fonte, fontWeight: 900, fontSize: 46, color: AZUL, background: AMARELO, borderRadius: 22, padding: '10px 26px'}}>{item.preco}</div>
    </AbsoluteFill>
    <Legenda texto={item.fala} />
  </AbsoluteFill>);
};

export const Reel: React.FC<Props> = (p) => {
  const f = useCurrentFrame();
  const total = duracao(p);
  const aviso = interpolate(f, [total - F, total - F + 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (<AbsoluteFill style={{background: AZUL}}>
    <Sequence from={0} durationInFrames={G}>
      <Fundo foto={p.itens[0].foto} dur={G} />
      <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center', paddingTop: 260}}>
        <div style={{fontFamily: fonte, fontWeight: 900, fontSize: 120, lineHeight: 1.05, color: 'white', textAlign: 'center', padding: '0 50px',
          background: 'rgba(1,45,107,.82)', borderRadius: 48, paddingTop: 30, paddingBottom: 30, border: `8px solid ${AMARELO}`,
          transform: `scale(${interpolate(f, [0, 8], [0.8, 1], {extrapolateRight: 'clamp'})})`}}>{p.gancho}</div>
      </AbsoluteFill>
    </Sequence>
    {p.itens.map((it, i) => (
      <Sequence key={i} from={G + i * P} durationInFrames={P}><Produto item={it} i={i} n={p.itens.length} /></Sequence>))}
    <Sequence from={total - F} durationInFrames={F}>
      <AbsoluteFill style={{background: VIVO, justifyContent: 'center', alignItems: 'center'}}>
        <Img src={staticFile('logo.png')} style={{width: 520}} />
        <div style={{marginTop: 60, fontFamily: fonte, fontWeight: 900, fontSize: 110, color: AMARELO, textAlign: 'center'}}>{p.fecho}</div>
        <div style={{marginTop: 40, fontFamily: fonte, fontSize: 38, color: 'white', opacity: aviso}}>Preço sujeito a alteração</div>
      </AbsoluteFill>
    </Sequence>
  </AbsoluteFill>);
};
