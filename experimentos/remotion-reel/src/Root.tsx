import React from 'react';
import {Composition} from 'remotion';
import {Reel, Props, duracao} from './Reel';

const padrao: Props = {
  gancho: 'Achados até R$ 30',
  itens: [
    {foto: 'p1.jpg', nome: 'Organizador de cozinha', preco: 'R$ 24,90', fala: 'Pia bagunçada? Resolve em um minuto.'},
    {foto: 'p2.jpg', nome: 'Porta-temperos giratório', preco: 'R$ 27,50', fala: 'Tudo à mão, sem abrir armário.'},
    {foto: 'p3.jpg', nome: 'Potes herméticos', preco: 'R$ 19,90', fala: 'Mantém os mantimentos organizados.'},
  ],
  fecho: 'Comente QUERO',
};
export const Root: React.FC = () => (
  <Composition id="Reel" component={Reel} width={1080} height={1920} fps={30}
    durationInFrames={duracao(padrao)} defaultProps={padrao}
    calculateMetadata={({props}) => ({durationInFrames: duracao(props as Props)})} />
);
