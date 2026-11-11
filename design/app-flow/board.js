import {screens,esc} from './screens.js';
document.getElementById('flow-screens').innerHTML=screens.map((s,i)=>{
 const num=String(i+1).padStart(2,'0'),url=`app.html?screen=${s.id}`;
 return `<a class="screen-card" href="${url}" aria-label="Open screen ${num}: ${esc(s.title)}"><div class="screen-shot"><img src="screenshots/${num}-${s.id}.jpg" alt="" loading="eager"></div><div class="screen-caption"><p class="eyebrow">${num} / ${s.phase}</p><h2>${s.title}</h2><p>${s.description}</p><div class="screen-gate"><span>DECISION BOUNDARY</span>${s.gate}</div></div></a>`;
}).join('');
document.getElementById('state-links').innerHTML=screens.filter(s=>Object.keys(s.states).length>1).map(s=>`<div class="state-group"><h3>${esc(s.name)}</h3><div>${Object.entries(s.states).slice(1).map(([id,name])=>`<a href="app.html?screen=${s.id}&state=${id}">${esc(name)}</a>`).join('')}</div></div>`).join('');
