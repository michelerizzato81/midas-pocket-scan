/**
 * Isolated candidate contract, not wired to the installed APK.
 * No HTTP implementation, credentials, wallet access or transaction capability.
 * Transport is injected by an independently authorized, fixed-origin adapter.
 */
import { parseAddress, inspectEvidence, type EvidenceMode } from './model.ts';
export type InspectRequest = Readonly<{
  version: 1;
  network: 'solana-mainnet';
  mint: string;
  requestId: string;
}>;
export type Transport = (request: InspectRequest) => Promise<unknown>;
type Obj = Record<string, unknown>;
const object = (value: unknown): Obj | null =>
  typeof value === 'object' && value !== null && !Array.isArray(value) ? value as Obj : null;
const EXACT_KEYS = ['version','network','mint','requestId','mode','collectedAt','rpc','price'].sort().join('|');
export function makeRequest(input: unknown, requestId: unknown): InspectRequest {
  const mint = parseAddress(input);
  if (!mint) throw new Error('Invalid public mint address');
  if (typeof requestId !== 'string' || !/^[a-f0-9]{32}$/.test(requestId))
    throw new Error('Invalid request correlation identifier');
  return Object.freeze({version:1,network:'solana-mainnet',mint,requestId});
}
export function validateResponse(request: InspectRequest, raw: unknown, expectedMode: EvidenceMode, now: number) {
  const r = object(raw);
  if (!r || Object.keys(r).sort().join('|') !== EXACT_KEYS)
    throw new Error('Invalid gateway envelope');
  if (r.version !== 1 || r.network !== request.network || r.mint !== request.mint || r.requestId !== request.requestId)
    throw new Error('Response does not match request');
  if (r.mode !== expectedMode || (expectedMode !== 'synthetic' && expectedMode !== 'imported_unverified'))
    throw new Error('Evidence mode mismatch');
  if (!Number.isSafeInteger(now) || now < 0 || typeof r.collectedAt !== 'number' ||
      !Number.isSafeInteger(r.collectedAt) || r.collectedAt < 0 ||
      r.collectedAt > now + 5 || now - r.collectedAt > 60)
    throw new Error('Stale or future gateway response');
  const rpc = object(r.rpc);
  if (!rpc || rpc.jsonrpc !== '2.0' || rpc.id !== 1 || rpc.error !== undefined)
    throw new Error('Invalid RPC envelope');
  if (r.price !== null && !object(r.price)) throw new Error('Invalid price response');
  // A correlated response is not proof of provider provenance or of wallet ownership.
  const inspection = inspectEvidence(request.mint, rpc, r.price, expectedMode, now);
  return Object.freeze({inspection, gatewayCollectedAt:r.collectedAt, providerProvenanceIndependentlyVerified:false});
}
export function createInspector(config: Readonly<{
  enabled: boolean;
  mode: EvidenceMode;
  transport: Transport;
  clock: () => number;
}>) {
  if (config.mode !== 'synthetic' && config.mode !== 'imported_unverified')
    throw new Error('Invalid evidence mode');
  const {enabled, mode, transport, clock} = config;
  let busy = false;
  let last = -Infinity;
  const used = new Set<string>();
  return async function inspect(input: unknown, requestId: unknown, consent: unknown) {
    if (enabled !== true) throw new Error('Gateway disabled');
    if (consent !== true) throw new Error('Explicit one-shot inspection consent required');
    const req = makeRequest(input, requestId);
    if (busy) throw new Error('One inspection at a time');
    if (used.has(req.requestId)) throw new Error('Request identifier reused');
    if (used.size >= 64) throw new Error('Session request budget exhausted');
    const now = clock();
    if (!Number.isSafeInteger(now) || now < 0 || now - last < 10)
      throw new Error('Invalid clock or request interval');
    busy = true;
    used.add(req.requestId);
    last = now;
    try {
      // No automatic fallback or retry. A missing quote must remain missing.
      const raw = await transport(req);
      return validateResponse(req, raw, mode, clock());
    } finally { busy = false; }
  };
}
