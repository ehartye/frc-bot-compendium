// Stop at the second yield. No outcome or score is sent to the packet compiler.
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const {trial} = await import(pathToFileURL(process.argv[2]));
const run = trial(JSON.parse(readFileSync(process.argv[3], 'utf8')));
const {cases, mechanismTypes} = run.next().value;
const concept = mechanismTypes.slice(0,3);
const decisions = cases.map(({id}) => ({
  id, concept, confidence:0, trade:'placeholder',
  preliminary:{type:concept[0], confidence:0, risk:'placeholder', test:'placeholder'}
}));
const assisted = run.next({arm:'unaided', decisions}).value.cases;
process.stdout.write(JSON.stringify({cases, mechanismTypes, assisted}));
