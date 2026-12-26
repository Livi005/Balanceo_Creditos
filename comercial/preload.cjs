const {contextBridge,ipcRenderer}=require('electron');
contextBridge.exposeInMainWorld('liviDesktop',{close:()=>ipcRenderer.send('livi:close')});
