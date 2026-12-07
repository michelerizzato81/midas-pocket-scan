/** Manual review-device opt-in. The SDK chooser, not this flag, selects the wallet. */
export function canOpenReviewWallet(os:unknown,model:unknown,acknowledged:unknown):boolean {
 return os==='android'&&(model==='sdk_gphone64_arm64'||acknowledged===true);
}
