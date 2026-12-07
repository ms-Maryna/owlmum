import { authFetch, requireLogin } from './auth.js';
import { formatTime } from './utils.js';

const dateInput = document.getElementById('historyDate');
const charts = document.getElementById('dailyCharts');
const status = document.getElementById('historyStatus');
const eventsList = document.getElementById('dailyEvents');
const sensors = [
  { key: 'temperature', name: 'Temperature', unit: '°C', colour: '#a76b43' },
  { key: 'humidity', name: 'Humidity', unit: '%', colour: '#477c8b' },
  { key: 'light_level', name: 'Ambient light', unit: '', colour: '#a28739' },
  { key: 'motion', name: 'Motion', unit: '', colour: '#557765' }
];
let requestNumber = 0;
function localDate(date) {
  return `${date.getFullYear()}-${String(date.getMonth()+1).padStart(2,'0')}-${String(date.getDate()).padStart(2,'0')}`;
}
function timestamp(value) {
  return new Date(/Z$|[+-]\d\d:\d\d$/.test(value) ? value : value + 'Z').getTime();
}
function drawChart(sensor, readings, start, end) {
  const col = document.createElement('div');
  col.className = 'col-md-6';
  const values = readings.filter(r => r.sensor === sensor.key && Number.isFinite(r.content));
  const numbers = values.map(r => r.content);
  let summary = 'No readings recorded';
  if (numbers.length) {
    if (sensor.key === 'motion') summary = `${numbers.filter(v => v > 0).length} samples with motion`;
    else if (sensor.key === 'light_level') summary = `Levels ${Math.min(...numbers)}–${Math.max(...numbers)}`;
    else summary = `${(numbers.reduce((a,b)=>a+b,0)/numbers.length).toFixed(1)} ${sensor.unit} average`;
  }
  col.innerHTML = `<section class="content-section p-4 h-100"><h2 class="h5">${sensor.name}</h2><p class="history-summary">${summary}</p></section>`;
  charts.appendChild(col);
  if (!numbers.length) return;
  const min = sensor.key === 'motion' || sensor.key === 'light_level' ? 0 : Math.floor(Math.min(...numbers))-1;
  const max = sensor.key === 'motion' ? 1 : sensor.key === 'light_level' ? 3 : Math.ceil(Math.max(...numbers))+1;
  const x = t => 48 + (t-start)/(end-start)*440;
  const y = v => 145 - (v-min)/(max-min)*125;
  let svg = `<svg class="history-chart" viewBox="0 0 515 190" role="img" aria-label="${sensor.name} over the selected day">`;
  const ticks = sensor.key === 'motion' ? [0,1] : sensor.key === 'light_level' ? [0,1,2,3] : [min,(min+max)/2,max];
  for (const tick of ticks) svg += `<line x1="48" x2="488" y1="${y(tick)}" y2="${y(tick)}" stroke="#dce1dc"/><text x="42" y="${y(tick)+4}" text-anchor="end" font-size="17" fill="#2f2418">${sensor.key==='motion'?(tick?'Yes':'No'):Number(tick.toFixed(1))}</text>`;
  for (let h=0;h<=24;h+=6) svg += `<text x="${48+h/24*440}" y="178" text-anchor="middle" font-size="17" fill="#2f2418">${String(h).padStart(2,'0')}:00</text>`;
  // Break the line across missing data rather than implying continuous readings.
  let path = '', previous = null;
  for (const r of values) {
    const t = timestamp(r.date_timestamp), px=x(t), py=y(r.content);
    if (previous === null || t-previous.time > 180000) path += ` M ${px} ${py}`;
    else if (sensor.key==='motion'||sensor.key==='light_level') path += ` H ${px} V ${py}`;
    else path += ` L ${px} ${py}`;
    svg += `<circle cx="${px}" cy="${py}" r="1.6" fill="${sensor.colour}"><title>${new Date(t).toLocaleTimeString()} — ${r.content} ${sensor.unit}</title></circle>`;
    previous={time:t};
  }
  svg += `<path d="${path}" fill="none" stroke="${sensor.colour}" stroke-width="2"/></svg>`;
  col.firstElementChild.insertAdjacentHTML('beforeend',svg);
  if(sensor.unit) col.firstElementChild.insertAdjacentHTML('beforeend',`<p class="small text-body-secondary mb-0">Min ${Math.min(...numbers).toFixed(1)} ${sensor.unit} · Max ${Math.max(...numbers).toFixed(1)} ${sensor.unit}</p>`);
}
async function loadDay() {
  const request = ++requestNumber;
  if (!dateInput.value) return;
  const start = new Date(dateInput.value+'T00:00:00');
  const end = new Date(start); end.setDate(end.getDate()+1);
  const params = new URLSearchParams({start:start.toISOString(),end:end.toISOString()});
  charts.replaceChildren(); eventsList.replaceChildren(); status.textContent='Loading readings…';
  try {
    const [r,e] = await Promise.all([authFetch('/api/reading?'+params),authFetch('/api/device/wake-events?'+params)]);
    if (!r.ok || !e.ok) throw new Error('Request failed');
    const [readings,events] = await Promise.all([r.json(),e.json()]);
    if(request!==requestNumber) return;
    status.textContent = readings.length ? '' : 'No sensor readings for this date.';
    sensors.forEach(s => drawChart(s,readings,start.getTime(),end.getTime()));
    if(!events.length) eventsList.textContent='No activity recorded for this date.';
    for(const event of events){const li=document.createElement('li');li.className='border-bottom py-2';li.textContent=`${formatTime(event.date_timestamp)} — ${event.source==='night_light'?'Bedside lamp turned on':'Motion detected'}`;eventsList.appendChild(li);}
  } catch(error) {if(request===requestNumber)status.textContent='Unable to load history. Please try again.';}
}
if(await requireLogin()){
  dateInput.value=localDate(new Date());dateInput.max=dateInput.value;
  dateInput.addEventListener('change',loadDay);await loadDay();
}
