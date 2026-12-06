// DompetKu - Local Offline SVG Chart Renderer (Grouped Cashflow Bar & Expense Doughnut)
(function () {
  const SVG_NS = 'http://www.w3.org/2000/svg';
  const DOUGHNUT_PALETTE = [
    '#4154f1',
    '#198754',
    '#b45309',
    '#012970',
    '#055160',
    '#dc3545',
    '#6f42c1',
  ];

  function createSvgEl(tag, attrs = {}) {
    const el = document.createElementNS(SVG_NS, tag);
    Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, String(v)));
    return el;
  }

  function formatRupiah(val) {
    return 'Rp ' + Math.round(val).toLocaleString('id-ID');
  }

  function formatAxisShort(val) {
    if (val === 0) return '0';
    if (val >= 1_000_000) {
      const m = val / 1_000_000;
      return (Number.isInteger(m) ? m : m.toFixed(1).replace('.', ',')) + ' jt';
    }
    if (val >= 1_000) {
      const k = val / 1_000;
      return (Number.isInteger(k) ? k : k.toFixed(0)) + ' rb';
    }
    return String(Math.round(val));
  }

  function niceCeiling(maxVal) {
    if (maxVal <= 0) return 100000;
    const magnitude = Math.pow(10, Math.floor(Math.log10(maxVal)));
    const normalized = maxVal / magnitude;
    let nice = 10;
    if (normalized <= 1) nice = 1;
    else if (normalized <= 2) nice = 2;
    else if (normalized <= 2.5) nice = 2.5;
    else if (normalized <= 5) nice = 5;
    return nice * magnitude;
  }

  function renderCashflowChart(container, data) {
    if (!container || !data || !data.has_cashflow_data) return;

    container.innerHTML = '';

    const legend = document.createElement('div');
    legend.className = 'chart-legend-row';
    legend.innerHTML = `
      <div class="chart-legend-item">
        <span class="chart-swatch" style="background-color:#198754;" aria-hidden="true"></span>
        <span>Pemasukan: <strong>${formatRupiah(data.total_pemasukan)}</strong></span>
      </div>
      <div class="chart-legend-item">
        <span class="chart-swatch" style="background-color:#dc3545;" aria-hidden="true"></span>
        <span>Pengeluaran: <strong>${formatRupiah(data.total_pengeluaran)}</strong></span>
      </div>
    `;
    container.appendChild(legend);

    const wrap = document.createElement('div');
    wrap.className = 'chart-canvas-wrap';

    const tooltip = document.createElement('div');
    tooltip.className = 'chart-tooltip';
    tooltip.setAttribute('aria-hidden', 'true');
    wrap.appendChild(tooltip);

    const width = 560;
    const height = 250;
    const padLeft = 58;
    const padRight = 16;
    const padTop = 18;
    const padBottom = 42;
    const plotW = width - padLeft - padRight;
    const plotH = height - padTop - padBottom;

    const maxVal = Math.max(
      ...data.pemasukan_mingguan,
      ...data.pengeluaran_mingguan,
      0
    );
    const yMax = niceCeiling(maxVal);
    const ticks = 4;

    const svg = createSvgEl('svg', {
      viewBox: `0 0 ${width} ${height}`,
      class: 'chart-svg',
      role: 'img',
      'aria-label': `Grafik Pemasukan dan Pengeluaran ${data.periode}`,
    });

    // Horizontal grid lines & Y axis labels
    for (let i = 0; i <= ticks; i++) {
      const ratio = i / ticks;
      const y = padTop + plotH - ratio * plotH;
      const val = yMax * ratio;

      svg.appendChild(
        createSvgEl('line', {
          x1: padLeft,
          y1: y,
          x2: width - padRight,
          y2: y,
          stroke: i === 0 ? '#cddfff' : '#ebeef4',
          'stroke-width': 1,
          'stroke-dasharray': i === 0 ? '0' : '3,3',
        })
      );

      const label = createSvgEl('text', {
        x: padLeft - 8,
        y: y + 4,
        'text-anchor': 'end',
        class: 'chart-axis-text',
      });
      label.textContent = formatAxisShort(val);
      svg.appendChild(label);
    }

    const count = data.labels.length;
    const groupW = plotW / count;
    const barW = Math.min(26, Math.max(14, groupW * 0.24));
    const barGap = 6;

    function showTooltip(idx, targetX, targetY) {
      const inc = data.pemasukan_mingguan[idx] || 0;
      const exp = data.pengeluaran_mingguan[idx] || 0;
      tooltip.innerHTML = `
        <div class="chart-tooltip-title">${data.labels[idx]}</div>
        <div class="chart-tooltip-row"><span class="chart-swatch" style="background:#198754"></span>Pemasukan: <strong>${formatRupiah(inc)}</strong></div>
        <div class="chart-tooltip-row"><span class="chart-swatch" style="background:#dc3545"></span>Pengeluaran: <strong>${formatRupiah(exp)}</strong></div>
      `;
      tooltip.style.left = `${(targetX / width) * 100}%`;
      tooltip.style.top = `${Math.max(8, (targetY / height) * 100 - 12)}%`;
      tooltip.classList.add('visible');
    }

    function hideTooltip() {
      tooltip.classList.remove('visible');
    }

    data.labels.forEach((lbl, idx) => {
      const centerX = padLeft + groupW * idx + groupW / 2;
      const incVal = data.pemasukan_mingguan[idx] || 0;
      const expVal = data.pengeluaran_mingguan[idx] || 0;

      const incH = yMax > 0 ? (incVal / yMax) * plotH : 0;
      const expH = yMax > 0 ? (expVal / yMax) * plotH : 0;

      const group = createSvgEl('g', {
        class: 'chart-bar-group',
        tabindex: '0',
        role: 'group',
        'aria-label': `${lbl}: Pemasukan ${formatRupiah(incVal)}, Pengeluaran ${formatRupiah(expVal)}`,
      });

      // Hit area for smooth hover & keyboard focus
      group.appendChild(
        createSvgEl('rect', {
          x: padLeft + groupW * idx + 4,
          y: padTop,
          width: groupW - 8,
          height: plotH,
          fill: 'transparent',
          class: 'chart-bar-hit',
        })
      );

      const incRect = createSvgEl('rect', {
        x: centerX - barW - barGap / 2,
        y: padTop + plotH - incH,
        width: barW,
        height: Math.max(incH, incVal > 0 ? 3 : 0),
        rx: 3,
        fill: '#198754',
        class: 'chart-bar-rect',
      });

      const expRect = createSvgEl('rect', {
        x: centerX + barGap / 2,
        y: padTop + plotH - expH,
        width: barW,
        height: Math.max(expH, expVal > 0 ? 3 : 0),
        rx: 3,
        fill: '#dc3545',
        class: 'chart-bar-rect',
      });

      group.appendChild(incRect);
      group.appendChild(expRect);

      const xText = createSvgEl('text', {
        x: centerX,
        y: height - 14,
        'text-anchor': 'middle',
        class: 'chart-axis-text',
      });
      xText.textContent = lbl.replace(/\s*\([^)]*\)/, '');
      const xSub = createSvgEl('text', {
        x: centerX,
        y: height - 1,
        'text-anchor': 'middle',
        class: 'chart-axis-subtext',
      });
      const rangeMatch = lbl.match(/\(([^)]+)\)/);
      xSub.textContent = rangeMatch ? `Tgl ${rangeMatch[1]}` : '';

      group.appendChild(xText);
      group.appendChild(xSub);

      const topY = padTop + plotH - Math.max(incH, expH, 24);
      group.addEventListener('mouseenter', () => showTooltip(idx, centerX, topY));
      group.addEventListener('focus', () => showTooltip(idx, centerX, topY));
      group.addEventListener('mouseleave', hideTooltip);
      group.addEventListener('blur', hideTooltip);

      svg.appendChild(group);
    });

    wrap.appendChild(svg);
    container.appendChild(wrap);
  }

  function describeArc(cx, cy, rOuter, rInner, startAngle, endAngle) {
    const rad = Math.PI / 180;
    const x1 = cx + rOuter * Math.cos(startAngle * rad);
    const y1 = cy + rOuter * Math.sin(startAngle * rad);
    const x2 = cx + rOuter * Math.cos(endAngle * rad);
    const y2 = cy + rOuter * Math.sin(endAngle * rad);

    const x3 = cx + rInner * Math.cos(endAngle * rad);
    const y3 = cy + rInner * Math.sin(endAngle * rad);
    const x4 = cx + rInner * Math.cos(startAngle * rad);
    const y4 = cy + rInner * Math.sin(startAngle * rad);

    const largeArc = endAngle - startAngle > 180 ? 1 : 0;

    return [
      `M ${x1} ${y1}`,
      `A ${rOuter} ${rOuter} 0 ${largeArc} 1 ${x2} ${y2}`,
      `L ${x3} ${y3}`,
      `A ${rInner} ${rInner} 0 ${largeArc} 0 ${x4} ${y4}`,
      'Z',
    ].join(' ');
  }

  function renderExpenseDoughnutChart(container, data) {
    if (!container || !data || !data.has_expense_data) return;

    container.innerHTML = '';

    const items = data.pengeluaran_kategori;
    const total = data.total_pengeluaran || items.reduce((s, x) => s + x.total, 0);

    const layout = document.createElement('div');
    layout.className = 'doughnut-layout';

    const visualWrap = document.createElement('div');
    visualWrap.className = 'doughnut-visual';

    const size = 220;
    const cx = size / 2;
    const cy = size / 2;
    const rOuter = 94;
    const rInner = 58;

    const svg = createSvgEl('svg', {
      viewBox: `0 0 ${size} ${size}`,
      class: 'doughnut-svg',
      role: 'img',
      'aria-label': `Grafik Doughnut Pengeluaran ${data.periode}`,
    });

    const centerLabel = document.createElement('div');
    centerLabel.className = 'doughnut-center';
    centerLabel.innerHTML = `
      <span class="doughnut-center-label">Total Keluar</span>
      <strong class="doughnut-center-val">${formatRupiah(total)}</strong>
    `;

    const sliceEls = [];
    const legendEls = [];

    function highlightItem(activeIdx) {
      sliceEls.forEach((el, i) => {
        el.style.opacity = activeIdx === null || activeIdx === i ? '1' : '0.45';
      });
      legendEls.forEach((el, i) => {
        el.classList.toggle('is-active', activeIdx === i);
      });
      if (activeIdx === null) {
        centerLabel.innerHTML = `
          <span class="doughnut-center-label">Total Keluar</span>
          <strong class="doughnut-center-val">${formatRupiah(total)}</strong>
        `;
      } else {
        const it = items[activeIdx];
        centerLabel.innerHTML = `
          <span class="doughnut-center-label">${it.nama} (${it.persentase}%)</span>
          <strong class="doughnut-center-val">${formatRupiah(it.total)}</strong>
        `;
      }
    }

    if (items.length === 1) {
      const color = DOUGHNUT_PALETTE[0];
      const ring = createSvgEl('circle', {
        cx,
        cy,
        r: (rOuter + rInner) / 2,
        fill: 'none',
        stroke: color,
        'stroke-width': rOuter - rInner,
        tabindex: '0',
        'aria-label': `${items[0].nama}: ${formatRupiah(items[0].total)} (${items[0].persentase}%)`,
        class: 'doughnut-slice',
      });
      ring.addEventListener('mouseenter', () => highlightItem(0));
      ring.addEventListener('focus', () => highlightItem(0));
      ring.addEventListener('mouseleave', () => highlightItem(null));
      ring.addEventListener('blur', () => highlightItem(null));
      svg.appendChild(ring);
      sliceEls.push(ring);
    } else {
      let currentAngle = -90;
      items.forEach((item, idx) => {
        const sliceAngle = total > 0 ? (item.total / total) * 360 : 0;
        const endAngle = currentAngle + sliceAngle;
        const color = DOUGHNUT_PALETTE[idx % DOUGHNUT_PALETTE.length];

        const path = createSvgEl('path', {
          d: describeArc(cx, cy, rOuter, rInner, currentAngle, endAngle),
          fill: color,
          stroke: '#ffffff',
          'stroke-width': 2,
          tabindex: '0',
          'aria-label': `${item.nama}: ${formatRupiah(item.total)} (${item.persentase}%)`,
          class: 'doughnut-slice',
        });

        path.addEventListener('mouseenter', () => highlightItem(idx));
        path.addEventListener('focus', () => highlightItem(idx));
        path.addEventListener('mouseleave', () => highlightItem(null));
        path.addEventListener('blur', () => highlightItem(null));

        svg.appendChild(path);
        sliceEls.push(path);
        currentAngle = endAngle;
      });
    }

    visualWrap.appendChild(svg);
    visualWrap.appendChild(centerLabel);

    const legendList = document.createElement('ul');
    legendList.className = 'doughnut-legend';

    items.forEach((item, idx) => {
      const color = DOUGHNUT_PALETTE[idx % DOUGHNUT_PALETTE.length];
      const li = document.createElement('li');
      li.className = 'doughnut-legend-item';
      li.tabIndex = 0;

      const left = document.createElement('div');
      left.className = 'doughnut-legend-left';
      const swatch = document.createElement('span');
      swatch.className = 'chart-swatch';
      swatch.style.backgroundColor = color;
      swatch.setAttribute('aria-hidden', 'true');
      const nameSpan = document.createElement('span');
      nameSpan.className = 'doughnut-legend-name';
      nameSpan.textContent = item.nama;
      left.appendChild(swatch);
      left.appendChild(nameSpan);

      const right = document.createElement('div');
      right.className = 'doughnut-legend-right';
      right.innerHTML = `<strong>${formatRupiah(item.total)}</strong> <span>(${item.persentase}%)</span>`;

      li.appendChild(left);
      li.appendChild(right);

      li.addEventListener('mouseenter', () => highlightItem(idx));
      li.addEventListener('focus', () => highlightItem(idx));
      li.addEventListener('mouseleave', () => highlightItem(null));
      li.addEventListener('blur', () => highlightItem(null));

      legendList.appendChild(li);
      legendEls.push(li);
    });

    layout.appendChild(visualWrap);
    layout.appendChild(legendList);
    container.appendChild(layout);
  }

  document.addEventListener('DOMContentLoaded', () => {
    const dataScript = document.getElementById('dompetkuChartData');
    if (!dataScript) return;

    let chartData = null;
    try {
      chartData = JSON.parse(dataScript.textContent);
    } catch {
      return;
    }

    renderCashflowChart(document.getElementById('cashflowChart'), chartData);
    renderExpenseDoughnutChart(document.getElementById('expenseDoughnutChart'), chartData);
  });
})();
