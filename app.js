/* =========================================================================
 * 英文阅读 · 边读边查
 * 功能：导入 PDF → 渲染（文字可选中）→ 长按选词 → 发音 + 音标 + 中文释义
 * ========================================================================= */
(function () {
  'use strict';

  // ---------- 元素 ----------
  const el = {
    viewer: document.getElementById('viewer'),
    empty: document.getElementById('empty'),
    progress: document.getElementById('progress'),
    progressText: document.getElementById('progress-text'),
    fileInput: document.getElementById('file-input'),
    popup: document.getElementById('popup'),
    popupWord: document.getElementById('popup-word'),
    popupPhonetic: document.getElementById('popup-phonetic'),
    popupMeaning: document.getElementById('popup-meaning'),
    popupSpeak: document.getElementById('popup-speak'),
    popupClose: document.getElementById('popup-close'),
    popupStar: document.getElementById('popup-star'),
    popupStarText: document.getElementById('popup-star-text'),
    wordbook: document.getElementById('wordbook'),
    wordbookList: document.getElementById('wordbook-list'),
    wordbookClose: document.getElementById('wordbook-close'),
    wordbookBackdrop: document.querySelector('.wordbook__backdrop'),
    btnImport: document.getElementById('btn-import'),
    btnImportEmpty: document.getElementById('btn-import-empty'),
    btnWordbook: document.getElementById('btn-wordbook')
  };

  // ---------- 状态 ----------
  let pdf = null;
  let pageData = [];          // 每页的 { page, vp, scale, container, rendered }
  let dict = null;            // { word: [phonetic, meaning] }
  let dictLoaded = false;
  let voice = null;           // 英文语音
  let currentWord = '';
  let renderObserver = null;

  const WB_KEY = 'en-reader-wordbook';

  // ---------- 工具 ----------
  function debounce(fn, ms) {
    let t;
    return function () {
      clearTimeout(t);
      const args = arguments, self = this;
      t = setTimeout(() => fn.apply(self, args), ms);
    };
  }

  // ---------- 词典 ----------
  async function loadDict() {
    try {
      const res = await fetch('./dict.json', { cache: 'force-cache' });
      if (!res.ok) throw new Error('dict fetch ' + res.status);
      dict = await res.json();
      dictLoaded = true;
      console.log('[dict] loaded', Object.keys(dict).length, 'entries');
    } catch (e) {
      console.warn('[dict] load failed:', e);
      dict = {};
      dictLoaded = true;
    }
  }

  function normalize(word) {
    return word.toLowerCase().trim();
  }

  // 词形还原（简单后缀处理）
  function lookup(word) {
    if (!dict) return null;
    let w = normalize(word);
    if (dict[w]) return dict[w];

    // 所有格 / 缩写：isn't -> is, they're -> they
    if (w.endsWith("n't")) { const b = w.slice(0, -3) + 'n'; if (dict[b]) return dict[b]; }
    if (w.endsWith("'re")) { const b = w.slice(0, -3); if (dict[b]) return dict[b]; }
    if (w.endsWith("'s")) w = w.slice(0, -2);
    if (dict[w]) return dict[w];

    const rules = [
      [/ies$/, 'y'], [/es$/, ''], [/s$/, ''],
      [/ied$/, 'y'], [/ed$/, ''],
      [/ing$/, ''], [/ingly$/, ''],
      [/ly$/, ''], [/er$/, ''], [/est$/, ''],
      [/ies$/, 'y']
    ];
    for (const [re, rep] of rules) {
      const c = w.replace(re, rep);
      if (c !== w && c.length >= 2 && dict[c]) return dict[c];
    }
    return null;
  }

  // ---------- 语音 ----------
  function initVoice() {
    if (!('speechSynthesis' in window)) return;
    const pick = () => {
      const vs = window.speechSynthesis.getVoices();
      voice = vs.find((v) => v.lang === 'en-US') ||
              vs.find((v) => v.lang && v.lang.startsWith('en')) || null;
    };
    pick();
    if (window.speechSynthesis.onvoiceschanged !== undefined) {
      window.speechSynthesis.onvoiceschanged = pick;
    }
  }

  function speak(word) {
    if (!('speechSynthesis' in window)) return;
    try {
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(word);
      u.lang = 'en-US';
      u.rate = 0.92;
      if (voice) u.voice = voice;
      u.onstart = () => el.popupSpeak.classList.add('is-speaking');
      u.onend = () => el.popupSpeak.classList.remove('is-speaking');
      u.onerror = () => el.popupSpeak.classList.remove('is-speaking');
      window.speechSynthesis.speak(u);
    } catch (e) {
      console.warn('[tts]', e);
    }
  }

  // ---------- 生词本 ----------
  function getWordbook() {
    try { return JSON.parse(localStorage.getItem(WB_KEY)) || []; }
    catch { return []; }
  }
  function setWordbook(list) {
    localStorage.setItem(WB_KEY, JSON.stringify(list));
  }
  function isSaved(word) {
    return getWordbook().some((it) => it.w === word.toLowerCase());
  }
  function toggleSave(word, phonetic, meaning) {
    let list = getWordbook();
    const w = word.toLowerCase();
    const idx = list.findIndex((it) => it.w === w);
    if (idx >= 0) list.splice(idx, 1);
    else list.unshift({ w: w, p: phonetic || '', t: meaning || '' });
    setWordbook(list);
    updateStar();
  }
  function updateStar() {
    const saved = isSaved(currentWord);
    el.popupStar.classList.toggle('is-saved', saved);
    el.popupStarText.textContent = saved ? '已收藏' : '收藏';
  }
  function renderWordbook() {
    const list = getWordbook();
    el.wordbookList.innerHTML = '';
    if (!list.length) {
      const p = document.createElement('p');
      p.className = 'wb-empty';
      p.textContent = '还没有收藏的单词，选中单词后点「收藏」即可加入。';
      el.wordbookList.appendChild(p);
      return;
    }
    list.forEach((it) => {
      const row = document.createElement('div');
      row.className = 'wb-item';
      row.innerHTML =
        '<span class="wb-item__word"></span>' +
        '<span class="wb-item__phonetic"></span>' +
        '<span class="wb-item__meaning"></span>' +
        '<button class="wb-item__speak" aria-label="朗读"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/></svg></button>' +
        '<button class="wb-item__del" aria-label="删除"><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg></button>';
      row.querySelector('.wb-item__word').textContent = it.w;
      row.querySelector('.wb-item__phonetic').textContent = it.p || '';
      row.querySelector('.wb-item__meaning').textContent = it.t || '';
      row.querySelector('.wb-item__speak').addEventListener('click', () => speak(it.w));
      row.querySelector('.wb-item__del').addEventListener('click', () => {
        setWordbook(getWordbook().filter((x) => x.w !== it.w));
        renderWordbook();
      });
      el.wordbookList.appendChild(row);
    });
  }

  // ---------- PDF 导入与渲染 ----------
  async function openFile(file) {
    if (!file) return;
    el.empty.hidden = true;
    showProgress('正在解析 PDF…');

    try {
      const buf = await file.arrayBuffer();
      pdfjsLib.GlobalWorkerOptions.workerSrc = 'vendor/pdf.worker.min.js';
      const task = pdfjsLib.getDocument({
        data: buf,
        standardFontDataUrl: 'vendor/standard_fonts/',
        cMapUrl: 'vendor/cmaps/',
        cMapPacked: true
      });
      pdf = await task.promise;

      showProgress('正在排版页面…');
      await setupPages();
      hideProgress();
    } catch (e) {
      hideProgress();
      alert('无法打开该 PDF：' + (e && e.message ? e.message : e));
      console.error(e);
    }
  }

  async function setupPages() {
    // 清空旧内容
    el.viewer.innerHTML = '';
    pageData = [];
    if (renderObserver) renderObserver.disconnect();
    renderObserver = new IntersectionObserver(onIntersect, {
      root: el.viewer,
      rootMargin: '150% 0px'
    });

    const count = pdf.numPages;
    for (let i = 1; i <= count; i++) {
      const page = await pdf.getPage(i);
      const base = page.getViewport({ scale: 1 });
      const available = Math.max(el.viewer.clientWidth - 24, 200);
      const scale = available / base.width;
      const vp = page.getViewport({ scale });

      const container = document.createElement('div');
      container.className = 'page';
      container.dataset.page = String(i);
      container.style.width = vp.width.toFixed(2) + 'px';
      container.style.height = vp.height.toFixed(2) + 'px';
      el.viewer.appendChild(container);

      const d = { page, vp, scale, container, rendered: false };
      pageData[i] = d;
      renderObserver.observe(container);
      if (i === 1 || i === 2) renderPage(i); // 前两页立即渲染
    }
    el.viewer.scrollTop = 0;
  }

  function onIntersect(entries) {
    entries.forEach((e) => {
      if (e.isIntersecting) {
        const n = Number(e.target.dataset.page);
        renderPage(n);
        renderObserver.unobserve(e.target);
      }
    });
  }

  async function renderPage(n) {
    const d = pageData[n];
    if (!d || d.rendered) return;
    d.rendered = true;

    const { page, vp, scale, container } = d;
    const dpr = Math.min(window.devicePixelRatio || 1, 2.5);
    const hiVp = page.getViewport({ scale: scale * dpr });

    const canvas = document.createElement('canvas');
    canvas.width = Math.floor(hiVp.width);
    canvas.height = Math.floor(hiVp.height);
    canvas.style.width = vp.width.toFixed(2) + 'px';
    canvas.style.height = vp.height.toFixed(2) + 'px';
    container.appendChild(canvas);

    const textLayer = document.createElement('div');
    textLayer.className = 'textLayer';
    textLayer.style.width = vp.width.toFixed(2) + 'px';
    textLayer.style.height = vp.height.toFixed(2) + 'px';
    container.appendChild(textLayer);

    try {
      const renderTask = page.render({
        canvasContext: canvas.getContext('2d'),
        viewport: hiVp
      });
      const textContent = await page.getTextContent();
      await pdfjsLib.renderTextLayer({
        textContentSource: textContent,
        container: textLayer,
        viewport: vp,
        textDivs: []
      }).promise;
      await renderTask.promise;
    } catch (e) {
      console.warn('[render] page', n, e);
    }
  }

  function showProgress(text) {
    el.progressText.textContent = text || '处理中…';
    el.progress.hidden = false;
  }
  function hideProgress() {
    el.progress.hidden = true;
  }

  // ---------- 选词 ----------
  const WORD_RE = /^[A-Za-z]+(?:['’-][A-Za-z]+)*$/;

  function getSelectedWord() {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed) return null;
    const text = sel.toString().replace(/\s+/g, ' ').trim();
    if (!text || text.length > 48) return null;
    if (!WORD_RE.test(text)) return null;
    return text;
  }

  const onSelection = debounce(function () {
    const word = getSelectedWord();
    if (word) {
      const info = lookup(word);
      const rect = getSelectionRect();
      showPopup(word, info, rect);
      speak(word); // 选中即发音
    }
  }, 160);

  function getSelectionRect() {
    const sel = window.getSelection();
    if (sel && sel.rangeCount > 0) {
      const r = sel.getRangeAt(0).getBoundingClientRect();
      if (r && (r.width || r.height)) return r;
    }
    return null;
  }

  // ---------- 单词弹窗 ----------
  function showPopup(word, info, rect) {
    currentWord = word;
    el.popupWord.textContent = word;
    el.popupPhonetic.textContent = info ? info[0] : '';
    el.popupMeaning.textContent = info
      ? info[1]
      : '该词未收录，可点喇叭听发音';
    updateStar();

    el.popup.hidden = false;
    el.popup.classList.remove('is-visible');
    // 先显示以测量尺寸，再定位
    requestAnimationFrame(() => {
      const pw = el.popup.offsetWidth;
      const ph = el.popup.offsetHeight;
      let x = window.innerWidth / 2;
      let y = window.innerHeight * 0.42;

      if (rect) {
        x = rect.left + rect.width / 2;
        // 默认弹窗位于选区上方（transform: translate(-50%,-100%)，top 即底部位置）
        y = rect.top - 10;
        // 上方放不下则放到下方
        if (y - ph < 8) {
          y = rect.bottom + 10 + ph;
        }
      }
      x = Math.min(Math.max(x, pw / 2 + 8), window.innerWidth - pw / 2 - 8);
      el.popup.style.left = x.toFixed(1) + 'px';
      el.popup.style.top = y.toFixed(1) + 'px';
      el.popup.classList.add('is-visible');
    });
  }

  function hidePopup() {
    el.popup.classList.remove('is-visible');
    el.popup.hidden = true;
    currentWord = '';
    el.popupSpeak.classList.remove('is-speaking');
  }

  // ---------- 事件绑定 ----------
  function bindEvents() {
    el.btnImport.addEventListener('click', () => el.fileInput.click());
    el.btnImportEmpty.addEventListener('click', () => el.fileInput.click());
    el.fileInput.addEventListener('change', (e) => {
      if (e.target.files && e.target.files[0]) openFile(e.target.files[0]);
      e.target.value = '';
    });

    // 拖拽（桌面）
    document.addEventListener('dragover', (e) => {
      e.preventDefault();
      document.body.classList.add('dragging');
    });
    document.addEventListener('dragleave', (e) => {
      if (e.relatedTarget === null) document.body.classList.remove('dragging');
    });
    document.addEventListener('drop', (e) => {
      e.preventDefault();
      document.body.classList.remove('dragging');
      const f = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
      if (f) openFile(f);
    });

    // 选词
    document.addEventListener('selectionchange', onSelection);
    document.addEventListener('touchend', () => setTimeout(onSelection, 120));

    // 弹窗按钮
    el.popupSpeak.addEventListener('click', (e) => {
      e.stopPropagation();
      if (currentWord) speak(currentWord);
    });
    el.popupClose.addEventListener('click', (e) => {
      e.stopPropagation();
      hidePopup();
    });
    el.popupStar.addEventListener('click', (e) => {
      e.stopPropagation();
      const info = lookup(currentWord);
      toggleSave(currentWord, info ? info[0] : '', info ? info[1] : '');
    });

    // 点击弹窗外部隐藏
    document.addEventListener('pointerdown', (e) => {
      if (el.popup.hidden) return;
      if (!el.popup.contains(e.target)) hidePopup();
    });

    // 生词本
    el.btnWordbook.addEventListener('click', () => {
      renderWordbook();
      el.wordbook.hidden = false;
    });
    el.wordbookClose.addEventListener('click', () => { el.wordbook.hidden = true; });
    el.wordbookBackdrop.addEventListener('click', () => { el.wordbook.hidden = true; });

    // 窗口尺寸变化时重新排版（节流，保持阅读位置）
    let resizeTimer;
    window.addEventListener('resize', () => {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(() => {
        if (!pdf) return;
        const v = el.viewer;
        const ratio = v.scrollTop / Math.max(v.scrollHeight - v.clientHeight, 1);
        setupPages().then(() => {
          v.scrollTop = ratio * Math.max(v.scrollHeight - v.clientHeight, 1);
        });
      }, 300);
    });

    // 滚动时收起弹窗（避免悬浮词与内容错位）
    el.viewer.addEventListener('scroll', hidePopup, { passive: true });

    // 首次交互时预热语音（iOS 上 speechSynthesis 需要用户手势）
    let warmedUp = false;
    function warmUpSpeech() {
      if (warmedUp || !('speechSynthesis' in window)) return;
      warmedUp = true;
      try {
        const u = new SpeechSynthesisUtterance(' ');
        u.volume = 0;
        u.rate = 10;
        window.speechSynthesis.speak(u);
      } catch (e) { /* 忽略 */ }
    }
    document.addEventListener('touchend', warmUpSpeech);
    document.addEventListener('pointerdown', warmUpSpeech);
  }

  // ---------- 启动 ----------
  async function boot() {
    bindEvents();
    initVoice();
    loadDict(); // 后台加载，不阻塞 UI
    if ('serviceWorker' in navigator) {
      try { navigator.serviceWorker.register('./sw.js'); } catch (e) { /* 忽略 */ }
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
