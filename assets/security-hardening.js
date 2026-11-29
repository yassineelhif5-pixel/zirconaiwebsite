"use strict";
(() => {
  const MAX_TEXT = 500;
  const safeUrl = (raw) => {
    try {
      const url = new URL(raw, location.href);
      return ["http:", "https:", "mailto:", "tel:"].includes(url.protocol) ? url.href : "#";
    } catch { return "#"; }
  };
  document.querySelectorAll('a[href]').forEach((link) => {
    const href = link.getAttribute('href') || '';
    if (/^\s*javascript:/i.test(href)) link.setAttribute('href', '#');
    if (link.target === '_blank') link.rel = 'noopener noreferrer';
  });
  document.querySelectorAll('input, textarea').forEach((field) => {
    if (!field.maxLength || field.maxLength < 0) field.maxLength = field.type === 'email' ? 254 : MAX_TEXT;
    if (field.type === 'email') {
      field.autocomplete = 'email'; field.inputMode = 'email'; field.spellcheck = false;
    }
  });
  const guardAnswer = document.querySelector('#ctHumanAnswer');
  if (guardAnswer) { guardAnswer.inputMode = 'numeric'; guardAnswer.autocomplete = 'off'; guardAnswer.maxLength = 4; }
  // Avoid leaking opener context when scripts open a new tab.
  const originalOpen = window.open;
  window.open = function(url, target, features) {
    return originalOpen.call(window, safeUrl(url), target, `${features || ''},noopener,noreferrer`);
  };
})();
