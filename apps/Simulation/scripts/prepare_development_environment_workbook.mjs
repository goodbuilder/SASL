// Make a separate development workbook bound to the inspected current world.
// Requires Codex's bundled @oai/artifact-tool; never overwrites the source XLSX.
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {Workbook, FileBlob, SpreadsheetFile} from '@oai/artifact-tool';

const [mode,input,output,world,installed,qa] = process.argv.slice(2);
if (!['inspect','update'].includes(mode) || !qa) throw new Error('mode input output source-world installed-world qa-directory required');
if (path.resolve(input)===path.resolve(output)) throw new Error('source workbook must be preserved');
const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(input));
const sheet = workbook.worksheets.getItem('EnvironmentContract');
await fs.mkdir(qa,{recursive:true});
const grid = sheet.getUsedRange().values;
console.log(JSON.stringify({rows:grid.length,firstRows:grid.slice(0,3)}));
if (mode==='inspect') {
  const blob=await workbook.render({sheetName:'EnvironmentContract',range:'A1:H8',scale:1,format:'png'});
  await fs.writeFile(path.join(qa,'environment_before.png'),new Uint8Array(await blob.arrayBuffer()));
} else {
  const bytes=await fs.readFile(world);
  const hash=crypto.createHash('sha256').update(bytes).digest('hex');
  if (!bytes.equals(await fs.readFile(installed))) throw new Error('source and installed world differ');
  const header=grid.findIndex(row=>row.includes('setting_id')&&row.includes('expected_sha256'));
  if (header<0) throw new Error('environment header missing');
  const settingCol=grid[header].indexOf('setting_id'), hashCol=grid[header].indexOf('expected_sha256');
  const selected=new Set(['source_world_asset','installed_world_asset','world_name','lighting_background','weather','wind_setting']);
  const changes=[];
  for (let r=header+1;r<grid.length;r++) if(selected.has(grid[r][settingCol])) {
    changes.push({row:r+1,column:hashCol+1,setting_id:grid[r][settingCol],before:grid[r][hashCol],after:hash});
    sheet.getCell(r,hashCol).values=[[hash]];
  }
  if(changes.length!==6) throw new Error('expected exactly six world identity cells');
  workbook.recalculate();
  const blob=await workbook.render({sheetName:'EnvironmentContract',range:'A1:H8',scale:1,format:'png'});
  await fs.writeFile(path.join(qa,'environment_after.png'),new Uint8Array(await blob.arrayBuffer()));
  await fs.mkdir(path.dirname(output),{recursive:true});
  await fs.access(output).then(()=>{throw new Error('development workbook exists');},()=>{});
  const result=await SpreadsheetFile.exportXlsx(workbook);await result.save(output);
  await fs.writeFile(path.join(qa,'environment_workbook_changes.json'),JSON.stringify({input_sha256:crypto.createHash('sha256').update(await fs.readFile(input)).digest('hex'),world_sha256:hash,changes},null,2));
  console.log(JSON.stringify({output,changed:changes.length}));
}
