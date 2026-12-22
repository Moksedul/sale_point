const dashboard = document.querySelector('.dashboard-content');
const period = dashboard.querySelector('#period');
const start = period.querySelector('[name=date_from]');
const end = period.querySelector('[name=date_to]');

document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    if (period.open) {
        period.open = false;
        period.querySelector('summary').focus();
    }
});
document.addEventListener('click', event => {
    if (!period.contains(event.target)) period.open = false;
});
start.oninput = () => { end.min = start.value; };
start.oninput();

// Build the ring from the same counts and colors as its legend.
const segments = [...dashboard.querySelectorAll('.status dl div')];
const total = segments.reduce((sum, item) => sum + Number(item.lastElementChild.textContent), 0);
if (total) {
    let offset = 0;
    const stops = segments.map(item => {
        const color = getComputedStyle(item.querySelector('dt'), '::before').backgroundColor;
        const prev = offset;
        offset += Number(item.lastElementChild.textContent) / total * 100;
        return color + ' ' + prev + '% ' + offset + '%';
    });
    dashboard.querySelector('.ring').style.background = 'conic-gradient(' + stops.join(',') + ')';
}

const plot = dashboard.querySelector('#plot');
const svg = dashboard.querySelector('#chart');
const tooltip = plot.querySelector('output');
const group = dashboard.querySelector('#group');
const sales = JSON.parse(dashboard.querySelector('#daily-sales').textContent);
const first = start.valueAsNumber;
const last = end.valueAsNumber;
const day = 86400000;
const days = (last - first) / day + 1;
const money = new Intl.NumberFormat('en-US', {maximumFractionDigits: 2});
const compact = new Intl.NumberFormat('en-US', {notation:'compact', maximumFractionDigits: 1});
const dateLabel = (time, unit) => new Date(time).toLocaleDateString('en-US', {
    timeZone: 'UTC',
    ...({Monthly: {month:'short', year:'2-digit'}, Yearly: {year:'numeric'}}[unit]
        || {month:'short', day:'numeric'})
});

// Bucket in UTC so daylight saving and the browser time zone cannot shift order dates.
function series(unit) {
    function bin(time) {
        const d = new Date(time);
        if (unit === 'Monthly') return d.getUTCFullYear() * 12 + d.getUTCMonth();
        if (unit === 'Yearly') return d.getUTCFullYear();
        return Math.floor((time - first) / (day * (unit === 'Weekly' ? 7 : 1)));
    }
    const base = bin(first);
    const points = Array.from({length: bin(last) - base + 1}, (_, i) => {
        const d = new Date(first);
        if (unit === 'Monthly') d.setUTCMonth(d.getUTCMonth() + i, 1);
        else if (unit === 'Yearly') d.setUTCFullYear(d.getUTCFullYear() + i, 0, 1);
        else d.setUTCDate(d.getUTCDate() + i * (unit === 'Weekly' ? 7 : 1));
        return {label: dateLabel(Math.max(first, d.getTime()), unit), invoiced: 0, profit: 0};
    });
    for (const row of sales) {
        const point = points[bin(Date.parse(row.date)) - base];
        point.invoiced += row.invoiced;
        point.profit += row.profit;
    }
    return points;
}

const units = [];
if (days <= 93) units.push('Daily');
if (days > 7 && days <= 730) units.push('Weekly');
if (days > 28 && days <= 3650) units.push('Monthly');
if (days > 365) units.push('Yearly');
for (const unit of units) group.add(new Option(unit, unit));
group.value = days <= 45 ? 'Daily' : days <= 150 ? 'Weekly' : days <= 3650 ? 'Monthly' : 'Yearly';
group.disabled = units.length === 1;
const colors = {invoiced: 'var(--cyan)', profit: 'var(--profit)'};
let selected = -1;

function draw() {
    const points = series(group.value);
    const width = plot.clientWidth, height = plot.clientHeight;
    if (!width) return;
    const left = 46, right = width - 12, bottom = height - 29;
    const values = points.flatMap(p => [p.invoiced, p.profit]);
    const high = Math.max(0, ...values), low = Math.min(0, ...values);
    const step = (high - low || 4) / 4;
    const power = 10 ** Math.floor(Math.log10(step));
    const tick = Math.ceil(step / power * 2) * power / 2;
    const min = Math.floor(low / tick) * tick, max = Math.ceil((high || tick) / tick) * tick;
    const x = i => left + (right - left) * (points.length === 1 ? .5 : i / (points.length - 1));
    const y = v => bottom - (v - min) / (max - min) * (bottom - 8);
    const markup = [];
    for (let i = 0; i <= Math.round((max - min) / tick); i++) {
        const value = min + tick * i, line = y(value);
        markup.push(`<path d="M${left} ${line}H${right}" stroke="var(--border)" stroke-dasharray="3 4" stroke-width="1"/>
            <text x="${left - 9}" y="${line + 4}" text-anchor="end">${compact.format(value)}</text>`);
    }
    const labels = Math.min(points.length, Math.max(2, Math.floor((right - left) / 70)));
    for (let i = 0; i < labels; i++) {
        const index = Math.round(i / Math.max(1, labels - 1) * (points.length - 1));
        markup.push(`<text x="${Math.min(x(index),width-23)}" y="${height-2}" text-anchor="middle">${points[index].label}</text>`);
    }
    for (const [key, color] of Object.entries(colors)) {
        const path = points.map((p, i) => {
            if (!i) return `M${x(0)} ${y(p[key])}`;
            const mid = (x(i-1) + x(i)) / 2;
            return `C${mid} ${y(points[i-1][key])} ${mid} ${y(p[key])} ${x(i)} ${y(p[key])}`;
        }).join(' ');
        const fill = points.length === 1 ? '' : `<path d="${path} L${right} ${y(0)}H${left}Z" fill="url(#${key})" stroke="none"/>`;
        markup.push(`<defs><linearGradient id="${key}" x2="0" y2="1">
            <stop stop-color="${color}" stop-opacity=".19"/><stop offset="1" stop-color="${color}" stop-opacity=".015"/>
            </linearGradient></defs>
            ${fill}
            <path d="${path}" stroke="${color}" stroke-width="2.6"/>
            <circle cx="${x(points.length - 1)}" cy="${y(points.at(-1)[key])}" r="4" fill="${color}" stroke="var(--surface)"/>`);
    }
    svg.innerHTML = markup.join('') + '<g id="cursor"></g>';
    const cursor = svg.querySelector('g');
    function hide() {
        tooltip.hidden = true;
        selected = -1;
        cursor.replaceChildren();
    }
    hide();
    if (!sales.length) {
        svg.innerHTML = `<text x="50%" y="50%" text-anchor="middle">No confirmed orders in this period</text>`;
        return;
    }
    function show(i) {
        selected = Math.min(points.length - 1, Math.max(0, i));
        const p = points[selected], px = x(selected);
        cursor.innerHTML = `<path d="M${px} 4V${bottom}" stroke="var(--muted)" stroke-dasharray="3 4"/>` +
            Object.entries(colors).map(([key,color]) =>
                `<circle cx="${px}" cy="${y(p[key])}" r="5" stroke="var(--surface)" fill="${color}"/>`).join('');
        tooltip.textContent = p.label + '\nInvoiced  ৳' + money.format(p.invoiced) + '\nOrder profit  ৳' + money.format(p.profit);
        tooltip.hidden = false;
        tooltip.style.left = (px + tooltip.offsetWidth + 10 < width ? px+10 : Math.max(0,px-tooltip.offsetWidth-10)) + 'px';
    }
    plot.onpointermove = plot.onpointerdown = event => {
        const px = event.clientX - svg.getBoundingClientRect().left;
        show(Math.round((px - left)/(right - left) * (points.length - 1)));
    };
    plot.onpointerleave = plot.onblur = hide;
    plot.onkeydown = event => {
        if (event.key === 'Escape') hide();
        if (['ArrowLeft','ArrowRight'].includes(event.key)) {
            event.preventDefault();
            show(selected + (event.key === 'ArrowRight' ? 1 : -1));
        }
    };
}
group.onchange = draw;
new ResizeObserver(draw).observe(plot);
