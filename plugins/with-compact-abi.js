// Compact development branch only. Does not change package, permissions or signer.
const { withGradleProperties } = require('expo/config-plugins');
const { compactProperties } = require('./compact-abi-policy');
module.exports = function withCompactAbi(config) {
  return withGradleProperties(config, c => {
    c.modResults = compactProperties(c.modResults);
    return c;
  });
};
