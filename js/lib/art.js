// 🎨 그림 파일 (챗지피티 등으로 그린 그림을 tools/art_convert.py로 바꿔 art/ 에 넣어요)
// art/manifest.json 에 있는 그림만 써요. 없으면 원래 이모지를 그대로 보여 줘요.
import { html, useState, useEffect } from '../../vendor/preact-htm.js';

let manifest = null;
let loading = null;
export function loadArt() {
  if (!loading) loading = fetch('art/manifest.json', { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : {})).catch(() => ({})).then((m) => (manifest = m || {}));
  return loading;
}
// 그림 주소 (없으면 null)
export const artUrl = (id) => (id && manifest?.[id] ? `art/${manifest[id]}` : null);

export function useArt() {
  const [, set] = useState(0);
  useEffect(() => { if (!manifest) loadArt().then(() => set(1)); }, []);
  return artUrl;
}

// 그림이 있으면 그림, 없으면 이모지
export function Sprite({ id, emoji, className = '' }) {
  const url = useArt()(id);
  return url ? html`<img class=${'sprite ' + className} src=${url} alt="" draggable="false" />` : html`<span class=${className}>${emoji}</span>`;
}
