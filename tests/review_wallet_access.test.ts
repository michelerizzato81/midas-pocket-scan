import test from 'node:test';
import assert from 'node:assert/strict';
import {canOpenReviewWallet} from '../src/features/pocket-scan/review_wallet_access.ts';
test('known lab Android model preserves automated test',()=>assert.equal(canOpenReviewWallet('android','sdk_gphone64_arm64',false),true));
test('other Android device disabled without explicit acknowledgement',()=>assert.equal(canOpenReviewWallet('android','Seeker',false),false));
test('other Android device enabled only with explicit acknowledgement',()=>assert.equal(canOpenReviewWallet('android','Seeker',true),true));
test('truthy strings do not acknowledge',()=>assert.equal(canOpenReviewWallet('android','Seeker','true'),false));
test('non Android stays disabled',()=>assert.equal(canOpenReviewWallet('ios','sdk_gphone64_arm64',true),false));
test('unavailable model requires consent',()=>assert.equal(canOpenReviewWallet('android',undefined,false),false));
