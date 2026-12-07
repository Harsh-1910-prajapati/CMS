/* ============================================================
 * Native Canvas charts for the College Management System.
 * No charting library is used. Any canvas carrying data-chart,
 * data-labels and data-values is rendered automatically.
 * Supported types: bar, line.
 * ============================================================ */
(function () {
  'use strict';

  var DEFAULT_COLOR = '#2563EB';
  var GRID = '#E2E8F0';
  var TEXT = '#64748B';
  var TEXT_DARK = '#1E293B';

  function parseJSON(raw, fallback) {
    if (!raw) return fallback;
    try {
      var value = JSON.parse(raw);
      return Array.isArray(value) ? value : fallback;
    } catch (e) {
      return fallback;
    }
  }

  function compact(value) {
    var n = Number(value) || 0;
    if (Math.abs(n) >= 10000000) return (n / 10000000).toFixed(1).replace(/\.0$/, '') + ' Cr';
    if (Math.abs(n) >= 100000) return (n / 100000).toFixed(1).replace(/\.0$/, '') + ' L';
    if (Math.abs(n) >= 1000) return (n / 1000).toFixed(1).replace(/\.0$/, '') + ' K';
    return new Intl.NumberFormat('en-IN', { maximumFractionDigits: 1 }).format(n);
  }

  function niceScale(max) {
    if (!isFinite(max) || max <= 0) max = 1;
    var rough = max / 4;
    var magnitude = Math.pow(10, Math.floor(Math.log10(rough)));
    var normalised = rough / magnitude;
    var step = (normalised <= 1 ? 1 : normalised <= 2 ? 2 : normalised <= 5 ? 5 : 10) * magnitude;
    var top = Math.ceil(max / step) * step;
    return { top: top || step, step: step };
  }

  function rgba(hex, alpha) {
    var value = (hex || DEFAULT_COLOR).replace('#', '');
    if (value.length === 3) value = value[0] + value[0] + value[1] + value[1] + value[2] + value[2];
    var num = parseInt(value, 16);
    if (isNaN(num)) return 'rgba(37,99,235,' + alpha + ')';
    return 'rgba(' + ((num >> 16) & 255) + ',' + ((num >> 8) & 255) + ',' + (num & 255) + ',' + alpha + ')';
  }

  function roundRect(ctx, x, y, w, h, r) {
    var radius = Math.min(r, w / 2, h / 2);
    if (radius <= 0) {
      ctx.fillRect(x, y, w, h);
      return;
    }
    ctx.beginPath();
    if (ctx.roundRect) {
      ctx.roundRect(x, y, w, h, [radius, radius, 0, 0]);
      ctx.fill();
      return;
    }
    ctx.moveTo(x + radius, y);
    ctx.lineTo(x + w - radius, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + radius);
    ctx.lineTo(x + w, y + h);
    ctx.lineTo(x, y + h);
    ctx.lineTo(x, y + radius);
    ctx.quadraticCurveTo(x, y, x + radius, y);
    ctx.closePath();
    ctx.fill();
  }

  function tooltipFor(box) {
    var tip = box.querySelector('.chart-tooltip');
    if (!tip) {
      tip = document.createElement('div');
      tip.className = 'chart-tooltip';
      tip.setAttribute('role', 'status');
      tip.style.cssText = 'position:absolute;z-index:5;pointer-events:none;opacity:0;transition:opacity .12s;' +
        'background:#142B4F;color:#fff;border-radius:6px;padding:5px 8px;font-size:11px;line-height:1.4;' +
        'box-shadow:0 4px 12px rgba(20,43,79,.22);white-space:nowrap;transform:translate(-50%,-100%);';
      box.appendChild(tip);
    }
    return tip;
  }

  function draw(canvas) {
    var box = canvas.parentElement;
    if (!box) return;
    var rect = box.getBoundingClientRect();
    var width = Math.max(280, Math.floor(rect.width));
    var height = Math.max(160, Math.floor(rect.height));
    var dpr = window.devicePixelRatio || 1;
    canvas.width = Math.floor(width * dpr);
    canvas.height = Math.floor(height * dpr);
    canvas.style.width = width + 'px';
    canvas.style.height = height + 'px';

    var ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, width, height);

    var labels = parseJSON(canvas.getAttribute('data-labels'), []);
    var values = parseJSON(canvas.getAttribute('data-values'), []).map(function (v) {
      var n = parseFloat(v);
      return isFinite(n) ? n : 0;
    });
    var type = canvas.getAttribute('data-chart') || 'bar';
    var color = canvas.getAttribute('data-color') || (type === 'bar' ? DEFAULT_COLOR : '#0F9D8A');
    var pad = { top: 12, right: 12, bottom: 30, left: 42 };
    var plotW = Math.max(10, width - pad.left - pad.right);
    var plotH = Math.max(10, height - pad.top - pad.bottom);

    if (!labels.length || !values.length) {
      ctx.fillStyle = TEXT;
      ctx.font = '12px system-ui, -apple-system, Segoe UI, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('No data available for this period', width / 2, height / 2);
      return;
    }

    var scale = niceScale(Math.max.apply(null, values));
    var baseY = pad.top + plotH;

    // Grid and Y-axis labels.
    ctx.font = '10px system-ui, -apple-system, Segoe UI, sans-serif';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    for (var i = 0; i <= 4; i++) {
      var y = pad.top + plotH - (plotH * i / 4);
      ctx.strokeStyle = GRID;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(pad.left, Math.round(y) + 0.5);
      ctx.lineTo(width - pad.right, Math.round(y) + 0.5);
      ctx.stroke();
      ctx.fillStyle = TEXT;
      ctx.fillText(compact(scale.step * i), pad.left - 7, y);
    }

    var n = Math.min(labels.length, values.length);
    var band = plotW / n;
    var points = [];
    for (var j = 0; j < n; j++) {
      points.push({
        x: pad.left + band * j + band / 2,
        y: pad.top + plotH - (values[j] / scale.top) * plotH,
        label: String(labels[j]),
        value: values[j]
      });
    }

    if (type === 'line') {
      // Soft area fill under the line.
      var gradient = ctx.createLinearGradient(0, pad.top, 0, baseY);
      gradient.addColorStop(0, rgba(color, 0.24));
      gradient.addColorStop(1, rgba(color, 0.01));
      ctx.beginPath();
      ctx.moveTo(points[0].x, baseY);
      points.forEach(function (p) { ctx.lineTo(p.x, p.y); });
      ctx.lineTo(points[points.length - 1].x, baseY);
      ctx.closePath();
      ctx.fillStyle = gradient;
      ctx.fill();

      ctx.beginPath();
      points.forEach(function (p, idx) {
        if (idx === 0) ctx.moveTo(p.x, p.y);
        else ctx.lineTo(p.x, p.y);
      });
      ctx.strokeStyle = color;
      ctx.lineWidth = 2.5;
      ctx.lineJoin = 'round';
      ctx.lineCap = 'round';
      ctx.stroke();

      points.forEach(function (p) {
        ctx.beginPath();
        ctx.arc(p.x, p.y, 3.2, 0, Math.PI * 2);
        ctx.fillStyle = '#FFFFFF';
        ctx.fill();
        ctx.strokeStyle = color;
        ctx.lineWidth = 2;
        ctx.stroke();
      });
    } else {
      var barW = Math.max(4, Math.min(46, band * 0.58));
      var barGradient = ctx.createLinearGradient(0, pad.top, 0, baseY);
      barGradient.addColorStop(0, color);
      barGradient.addColorStop(1, rgba(color, 0.72));
      ctx.fillStyle = barGradient;
      points.forEach(function (p) {
        var barH = Math.max(1, baseY - p.y);
        roundRect(ctx, p.x - barW / 2, p.y, barW, barH, 4);
      });
    }

    // X-axis labels.
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillStyle = TEXT;
    points.forEach(function (p) {
      var text = p.label.length > 10 ? p.label.slice(0, 9) + '…' : p.label;
      ctx.fillText(text, p.x, baseY + 8);
    });

    // Baseline.
    ctx.strokeStyle = GRID;
    ctx.beginPath();
    ctx.moveTo(pad.left, Math.round(baseY) + 0.5);
    ctx.lineTo(width - pad.right, Math.round(baseY) + 0.5);
    ctx.stroke();

    // Hover tooltip — bound once per canvas.
    if (!canvas.dataset.chartBound) {
      canvas.dataset.chartBound = '1';
      canvas.addEventListener('mousemove', function (event) {
        var bounds = canvas.getBoundingClientRect();
        var x = event.clientX - bounds.left;
        var index = Math.max(0, Math.min(points.length - 1, Math.floor((x - pad.left) / band)));
        var point = points[index];
        if (!point) return;
        var tip = tooltipFor(box);
        tip.textContent = point.label + '  ·  ' + compact(point.value);
        tip.style.left = Math.max(50, Math.min(width - 50, point.x)) + 'px';
        tip.style.top = Math.max(38, point.y - 8) + 'px';
        tip.style.opacity = '1';
      });
      canvas.addEventListener('mouseleave', function () {
        var tip = box.querySelector('.chart-tooltip');
        if (tip) tip.style.opacity = '0';
      });
    }
  }

  function renderAll() {
    var canvases = document.querySelectorAll('canvas[data-chart]');
    Array.prototype.forEach.call(canvases, draw);
  }

  function schedule() {
    if (schedule.frame) return;
    schedule.frame = window.requestAnimationFrame(function () {
      schedule.frame = null;
      renderAll();
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', renderAll);
  } else {
    renderAll();
  }
  window.addEventListener('resize', schedule);
  if (window.ResizeObserver) {
    var observer = new ResizeObserver(schedule);
    Array.prototype.forEach.call(document.querySelectorAll('.chart-box'), function (box) {
      observer.observe(box);
    });
  }
})();
