'use strict';
// Voice for the web tabs (user, 2026-11-24): speech -> text with the browser's own recognizer
// (Edge Web Speech, th-TH; audio is processed by Microsoft's cloud) and claude's replies read
// aloud with speechSynthesis (Thai voice, text only - code / tables / paths skipped).

const Voice = (() => {
  const LANG = 'th-TH';
  const Rec = typeof window !== 'undefined' && (window.SpeechRecognition || window.webkitSpeechRecognition);
  const synth = typeof window !== 'undefined' ? window.speechSynthesis : null;
  const MAX_CHARS = 1500;          // longer replies: the start is read, the rest stays on screen

  // ---- text claude wrote -> text worth hearing
  const EMOJI = /[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}\u{FE0F}\u{200D}\u{20E3}]/gu;
  function speakable(text) {
    let s = String(text || '').replace(/\u0001/g, '');
    s = s.replace(/```[\s\S]*?(?:```|$)/g, ' ');                       // code blocks
    const out = [];
    for (let line of s.split('\n')) {
      if (/^\s*\|/.test(line)) continue;                                   // table rows
      if (/^\s*[─━═\-_*=]{3,}\s*$/.test(line)) continue;                   // rules / underlines
      if (/^\s*⌨️/.test(line)) continue;                                   // the prefill line
      line = line.replace(/https?:\/\/\S+/g, ' ')
        .replace(/`([^`]*)`/g, (m, c) => /[\\/:.=(){}<>$]|^-/.test(c) || c.length > 40 ? ' ' : c)
        .replace(/(?:[A-Za-z]:)?[\\/]?(?:[\w.-]+[\\/])+[\w.-]*(?::\d+)?/g, ' ')   // paths
        .replace(/\b[\w-]+\.(?:py|js|ts|ps1|md|json|html|css|xlsx|log|txt|yml|env)\b(?::\d+)?/g, ' ')
        .replace(/[▰▱]+/g, ' ')
        .replace(EMOJI, ' ')
        .replace(/\*\*|__|~~|^\s*#{1,6}\s+|^\s*>\s?|^\s*[-*+]\s+|^\s*\d+\.\s+/g, ' ')
        .replace(/[*_#|]/g, ' ')
        .replace(/[ \t]{2,}/g, ' ').trim();
      if (/[\p{L}\p{N}]/u.test(line)) out.push(line);
    }
    let r = out.join('\n');
    if (r.length > MAX_CHARS) r = r.slice(0, MAX_CHARS).replace(/\s\S*$/, '') + '\nที่เหลือดูบนจอ';
    return r;
  }

  // the engine cuts long utterances: speak line by line, long lines split at spaces
  function chunks(text, max = 180) {
    const out = [];
    for (const line of text.split('\n')) {
      let rest = line.trim();
      while (rest.length > max) {
        let cut = rest.lastIndexOf(' ', max);
        if (cut < max / 2) cut = max;
        out.push(rest.slice(0, cut).trim());
        rest = rest.slice(cut).trim();
      }
      if (rest) out.push(rest);
    }
    return out;
  }

  // ---- speech out
  let voice = null;
  function pickVoice() {
    if (!synth) return null;
    const th = synth.getVoices().filter(v => /^th(-|_|$)/i.test(v.lang));
    voice = th.find(v => /premwadee/i.test(v.name) && /natural|online/i.test(v.name))
      || th.find(v => /natural|online/i.test(v.name)) || th[0] || null;
    return voice;
  }
  if (synth) { pickVoice(); synth.addEventListener && synth.addEventListener('voiceschanged', pickVoice); }

  let speakGen = 0;
  function speak(text, onDone) {
    stopSpeaking();
    const parts = chunks(speakable(text));
    if (!synth || !parts.length) { if (onDone) setTimeout(onDone, 0); return false; }
    const gen = ++speakGen;
    let left = parts.length;
    for (const p of parts) {
      const u = new SpeechSynthesisUtterance(p);
      u.lang = LANG;
      if (voice || pickVoice()) u.voice = voice;
      u.onend = u.onerror = () => { if (gen === speakGen && --left === 0 && onDone) onDone(); };
      synth.speak(u);
    }
    return true;
  }
  function stopSpeaking() {
    speakGen++;
    if (synth && (synth.speaking || synth.pending)) synth.cancel();
  }
  const speaking = () => !!synth && (synth.speaking || synth.pending);

  // ---- speech in: one utterance per listen(); interim text as it comes, final text at the end
  let rec = null;
  function listen({ onText, onEnd, onError } = {}) {
    if (!Rec) { if (onError) onError('unsupported'); return false; }
    stopListening(true);
    stopSpeaking();                                     // never hear our own voice
    const r = new Rec();
    r.lang = LANG; r.interimResults = true; r.continuous = false; r.maxAlternatives = 1;
    let final = '', err = '';
    r.onresult = e => {
      let interim = '';
      final = '';
      for (let i = 0; i < e.results.length; i++) {
        const t = e.results[i][0].transcript;
        if (e.results[i].isFinal) final += t; else interim += t;
      }
      if (onText) onText((final + interim).trim(), false);
    };
    r.onerror = e => { err = e.error || 'error'; };
    r.onend = () => {
      if (rec === r) rec = null;
      if (err && err !== 'no-speech' && err !== 'aborted' && onError) onError(err);
      if (onEnd) onEnd(final.trim(), err);
    };
    rec = r;
    try { r.start(); } catch (e) { rec = null; if (onError) onError(String(e.message || e)); return false; }
    return true;
  }
  // cancel = drop what was heard (onEnd gets err 'aborted'); otherwise keep it as the final text
  function stopListening(cancel) {
    const r = rec;
    rec = null;
    if (r) { try { cancel ? r.abort() : r.stop(); } catch (e) { /* already ended */ } }
  }
  const listening = () => !!rec;

  // a spoken menu answer -> its digit ("ข้อสอง", "2", "สอง"), else ''
  const TH_NUM = ['ศูนย์', 'หนึ่ง', 'สอง', 'สาม', 'สี่', 'ห้า', 'หก', 'เจ็ด', 'แปด', 'เก้า'];
  function digitOf(text) {
    const s = String(text || '').replace(/\s+/g, '').replace(/^(ตอบ)?(ข้อที่|ข้อ|เลือกข้อ|ตัวเลือก|เลือก)?/, '').replace(/(ครับ|ค่ะ|คะ|นะ)$/, '');
    if (/^[1-9]$/.test(s)) return s;
    const i = TH_NUM.indexOf(s);
    return i > 0 ? String(i) : (s === 'เอ็ด' ? '1' : '');
  }

  return { supported: !!Rec, digitOf, canSpeak: !!synth, speakable, chunks, speak, stopSpeaking, speaking,
    listen, stopListening, listening };
})();

if (typeof module !== 'undefined') module.exports = Voice;
