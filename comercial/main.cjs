const {app,BrowserWindow,ipcMain}=require('electron');
const path=require('node:path');
app.setAppUserModelId('com.livi.balanceocreditos');
const smoke=process.argv.includes('--smoke-test');
if(smoke){const dir=path.join(app.getPath('temp'),'livi-creditos-smoke-'+process.pid);require('node:fs').mkdirSync(dir,{recursive:true});app.setPath('userData',dir);}
app.whenReady().then(async()=>{
 const win=new BrowserWindow({width:1280,height:850,minWidth:360,minHeight:540,show:!smoke,backgroundColor:'#f3f5f9',icon:path.join(__dirname,'web/assets/icon.png'),autoHideMenuBar:true,webPreferences:{preload:path.join(__dirname,'preload.cjs'),contextIsolation:true,nodeIntegration:false,sandbox:true}});
 win.webContents.setWindowOpenHandler(()=>({action:'deny'}));
 win.webContents.on('will-navigate',(e,url)=>{if(url!==win.webContents.getURL())e.preventDefault()});
 ipcMain.on('livi:close',e=>{if(e.sender===win.webContents)win.close()});
 await win.loadFile(path.join(__dirname,'web/index.html'));
 if(smoke){
  try{
   await win.webContents.executeJavaScript(`(async()=>{const check=(ok,msg)=>{if(!ok)throw Error(msg)};document.querySelector('[data-page="actividades"]').click();check(document.querySelectorAll('tbody tr').length===8,'paginación');document.querySelector('[data-action="next"]').click();check(document.querySelector('.pager').innerText.includes('2 / 3'),'página 2');document.querySelector('#back').click();check(document.querySelector('h1').innerText.includes('incentivos'),'atrás');document.querySelector('#forward').click();check(document.querySelector('h1').innerText==='Actividades','adelante');document.querySelector('[data-page="resultados"]').click();document.querySelector('#iterations').value='20';document.querySelector('[data-action="optimize"]').click();for(let i=0;i<100&&!document.querySelector('[data-action="apply"]:not(:disabled)');i++)await new Promise(r=>setTimeout(r,50));check(!!document.querySelector('[data-action="apply"]:not(:disabled)'),'optimización');let r=Motor.evaluate(EXAMPLE);check(r.perfiles.length===3,'perfiles');check(Exports.xlsx([['test']]).length>200,'excel');return true})()`);
   app.exit(0);
  }catch(e){console.error(e);app.exit(1);}
 }
});
app.on('window-all-closed',()=>app.quit());
