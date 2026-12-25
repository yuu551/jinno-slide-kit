import { settings } from '../../shared/settings.mjs';

// エディターと発表者画面で、従来の「目標」と同じ資料別の設定を使う。
export function bindTimeLimit(input, name, onChange = () => {}) {
  const key = `mj-present:${name}:target`;
  const guess = name.match(/(\d+)\s*min/i)?.[1] || '';
  input.value = settings.getItem(key) ?? guess;
  if (!input.validity.valid) input.value = '';
  input.disabled = false;
  let minutes = input.value;
  const apply = (value) => {
    minutes = value;
    onChange(Number(value) * 60000);
  };
  // アプリ版は設定をファイルに保存するため、storage イベントが届かない。
  const channel = window.__TAURI_INTERNALS__ ? new BroadcastChannel(key) : null;
  if (channel) channel.onmessage = ({ data }) => {
    input.value = data;
    if (!input.validity.valid) input.value = '';
    apply(input.value);
    settings.setItem(key, minutes);
  };
  input.addEventListener('input', () => {
    if (!input.validity.valid) return;
    apply(input.value);
    settings.setItem(key, minutes);
    channel?.postMessage(minutes);
  });
  input.addEventListener('blur', () => { input.value = minutes; });
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' || (e.key === 'Enter' && input.reportValidity())) input.blur();
  });
  window.addEventListener('storage', (e) => {
    if (e.key !== key) return;
    input.value = e.newValue ?? guess;
    if (!input.validity.valid) input.value = '';
    apply(input.value);
  });
  apply(minutes);
}
