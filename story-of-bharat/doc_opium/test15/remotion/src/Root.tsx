import React from 'react';
import {Composition} from 'remotion';
import {TradeMap} from './TradeMap';
export const Root: React.FC = () => (
  <Composition id="TradeMap" component={TradeMap} durationInFrames={150} fps={30} width={1920} height={1080} />
);
