const vm=require('vm'),fs=require('fs'),assert=require('assert');
const c={console};vm.createContext(c);vm.runInContext(fs.readFileSync('app/src/main/assets/multiplayer/lobby-ui.js','utf8'),c);
const checks=[];
for(const [name,conn,cur,version,expected] of [['IPv4',['tcp:ip4'],1,'4.7.0',true],['IPv6 only',['tcp:ip6'],1,'4.7.0',true],['dual-stack',['tcp:ip4','tcp:ip6'],1,'4.7.0',true],['no TCP',['gns'],1,'4.7.0',false],['full IPv6',['tcp:ip6'],4,'4.7.0',false],['wrong version',['tcp:ip6'],1,'4.6.0',false],['unknown count IPv6',['tcp:ip6'],null,'4.7.0',true]]){
 const row={type:'game',id:name.replaceAll(' ','-'),name,v:version,netv:[16384,104],players:{max:4},conn};if(cur!==null)row.players.cur=cur;
 const game=c.PcLobbyUi.parseListings(JSON.stringify(row)).games[0];assert.equal(game.joinable,expected,name);if(conn.includes('tcp:ip6'))assert(game.ipv6Tcp);checks.push({name,passed:true});console.log('PASS lobby '+name);
}
fs.writeFileSync('work/mp-ipv6-127/lobby-checks.json',JSON.stringify({passed:true,checks},null,2));
