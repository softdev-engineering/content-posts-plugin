const {ROSA,INK,foto,marca,buscador,tarjeta,ficha,chulo,cerrar}=require(process.env.REALISTA+'/tex.cjs');
// escena3d.py cuenta las letras: si cambias el largo de q, cambia ahí el 31 y el 22
const q='peluquería canina en Cartagena';
(async()=>{
 for(let k=8;k<=q.length;k++)await foto(buscador(q.slice(0,k),{letra:k>8?q[k-1].toLowerCase():''}),`t${String(k).padStart(2,'0')}.png`);
 await foto(buscador(q,{letra:'>'}),'t31.png');
 await foto(buscador(q,{cursor:false,res:true}),'resultados.png',390,844,3);
 await foto(tarjeta('Otra peluquería','sitio web'),'otra1.png',1000,360);
 await foto(tarjeta('Y otra peluquería','sitio web'),'otra2.png',1000,360);
 await foto(tarjeta('Y otra más','sitio web'),'otra3.png',1000,360);
 await foto(tarjeta('Tu peluquería','sitio web',ROSA),'tuya.png',1000,360);
 await foto(ficha(chulo,ROSA),'check.png',300,300);
 await foto(ficha(marca('google',176)),'google.png',300,300);
 // sitio.png: aquí va una captura REAL de tu producto a 390x844; esta es un sitio de muestra dibujado
 await foto(`<div style="background:${INK};color:#fff;padding:64px 24px 34px"><div style="font-size:20px;font-weight:800;margin-bottom:120px">Tu peluquería</div><div style="font-size:44px;font-weight:800;line-height:1.05;letter-spacing:-1.5px">Baño y corte para tu perro</div></div><div style="padding:26px 24px">${['Baño','Corte','Uñas'].map(x=>`<div style="display:flex;justify-content:space-between;align-items:center;border:2px solid #e6e7ec;border-radius:20px;padding:20px;margin-bottom:14px;font-size:24px;font-weight:700">${x}<b style="background:${ROSA};color:#fff;border-radius:14px;padding:10px 18px;font-size:18px">Agendar</b></div>`).join('')}</div>`,'sitio.png',390,844,3);
 await cerrar();
})();
