import { validateReceipt } from '../../metalux/metalux.mjs';
let input = '';
for await (const chunk of process.stdin) input += chunk;
await validateReceipt(JSON.parse(input));
