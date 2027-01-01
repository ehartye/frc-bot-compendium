import {calculate, COMMON, FIELDS, NEEDS} from "../../../site/workbench/envelope.mjs";
const [mechanism,...args] = process.argv.slice(2);
const values = args.map(v => v.includes(",") ? v.split(",").map(Number) : Number(v));
try {
  if (!Object.hasOwn(FIELDS, mechanism)) throw Error("Unknown mechanism");
  const read = names => Object.fromEntries(names.split(" ").filter(Boolean).map(k => [k, values.shift()]));
  const task = read(NEEDS[mechanism]), model = read(COMMON+" "+FIELDS[mechanism]);
  if (values.length) throw Error("Extra arguments");
  console.log(JSON.stringify(calculate({mechanism, task, model})));
} catch (e) {
  console.log("Invalid inputs. " + e.message);
}
