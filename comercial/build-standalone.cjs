const fs=require('node:fs'),path=require('node:path');const dir=path.join(__dirname,'web');
let html=fs.readFileSync(path.join(dir,'index.html'),'utf8');
const data='data:image/png;base64,'+fs.readFileSync(path.join(dir,'assets/icon.png')).toString('base64');
html=html.replace(/<meta http-equiv="Content-Security-Policy"[^>]*>/,'').replace(/<link rel="manifest"[^>]*>/,'').replace(/<link rel="stylesheet" href="styles.css">/,'<style>'+fs.readFileSync(path.join(dir,'styles.css'),'utf8')+'</style>').replaceAll('assets/icon.png',data).replace(/<script defer src="([^"]+)"><\/script>/g,'');
const scripts=['example.js','motor.js','exports.js','app.js'].map(f=>{let s=fs.readFileSync(path.join(dir,f),'utf8');s=s.replaceAll('assets/icon.png',data).replace(/<\/script/gi,'<\\/script');return '<script>'+s+'</script>';}).join('');
html=html.replace('</body>',()=>scripts+'</body>');fs.mkdirSync(path.join(__dirname,'dist'),{recursive:true});fs.writeFileSync(path.join(__dirname,'dist','Livi_Balanceo_Creditos_Offline.html'),html);
