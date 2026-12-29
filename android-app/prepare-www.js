// Copies the game (../index.html) into www/ for the Android build
const fs=require('fs');fs.mkdirSync('www',{recursive:true});
fs.copyFileSync('../index.html','www/index.html');console.log('www/index.html updated');
