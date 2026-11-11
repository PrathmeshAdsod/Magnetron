const finishes={
  original:{description:"Current workspace styling.",palette:["#FFFFFF","#FAFAFA","#212121"]},
  graphite:{description:"Graphite rail · silver canvas · crisp hover borders · 120 ms",palette:["#F3F4F5","#22272B","#252D34"]},
  juniper:{description:"Sage rail · forest action panel · mint button · 170 ms",palette:["#F4F7F3","#214D3C","#DAEEDC"]},
  folio:{description:"Warm paper · editorial headings · mulberry actions · 190 ms",palette:["#F8F2E9","#F5E8E6","#683348"]}
};
const frame=document.getElementById("workspace");
const buttons=Array.from(document.querySelectorAll("[data-look]"));
const initial=new URLSearchParams(location.search).get("look");
let selected=Object.hasOwn(finishes,initial)?initial:"juniper";
function render(name) {
  selected=name;
  const finish=finishes[name];
  for(const button of buttons)button.setAttribute("aria-pressed",String(button.dataset.look===name));
  document.getElementById("description").textContent=finish.description;
  const palette=document.getElementById("palette");palette.replaceChildren();
  for(const hex of finish.palette){
    const swatch=document.createElement("i");swatch.style.setProperty("--sw",hex);swatch.setAttribute("aria-hidden","true");
    palette.append(swatch,document.createTextNode(hex));
  }
  history.replaceState(null,"","?look="+name);
  frame.contentWindow.postMessage({finish:name},location.origin);
}
for(const button of buttons)button.addEventListener("click",()=>render(button.dataset.look));
frame.addEventListener("load",()=>render(selected));
frame.src="./workspace.html?project=4119826605ec43e3b6e69421dab5ab8f&view=overview#"+selected;
render(selected);
