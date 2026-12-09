// Pure function shared by the Expo plugin and offline tests.
const KEY = 'reactNativeArchitectures';
function compactProperties(rows) {
  if (!Array.isArray(rows)) throw new TypeError('Expected Gradle property rows');
  const next = rows.filter(r => !(r && r.type === 'property' && r.key === KEY));
  return [...next, { type: 'property', key: KEY, value: 'arm64-v8a' }];
}
module.exports = { compactProperties };
