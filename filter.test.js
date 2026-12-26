const { test } = require('node:test');
const assert = require('node:assert/strict');
const { Filter } = require('./filter');

const settings = { spam: true, profanity: true };

test('공백, 구두점, 보이지 않는 문자를 제거하고 검사한다', () => {
  const filter = new Filter();
  for (const text of ['금 지어', '금.지어', '금\u200b지어']) {
    assert.equal(filter.check('g', 'u', text, { ...settings, spam: false }), '비속어 감지');
  }
  assert.equal(filter.check('g', 'u', '금지어', { spam: false, profanity: false }), null);
});

test('5초 안에 여섯 번째 메시지를 감지하고 서버별로 기록을 구분한다', () => {
  const filter = new Filter();
  for (let i = 0; i < 5; i++) {
    assert.equal(filter.check('g', 'u', `내용${i}`, settings, i * 100), null);
  }
  assert.equal(filter.check('g', 'u', '여섯번째', settings, 500), '도배 감지');
  assert.equal(filter.check('other', 'u', '여섯번째', settings, 500), null);
  assert.equal(filter.check('g', 'u', '새로운 내용', settings, 6000), null);
});

test('같은 내용은 세 번째부터 감지한다', () => {
  const filter = new Filter();
  assert.equal(filter.check('g', 'u', '같음', settings, 1), null);
  assert.equal(filter.check('g', 'u', '같음', settings, 2), null);
  assert.equal(filter.check('g', 'u', '같음', settings, 3), '도배 감지');
});
