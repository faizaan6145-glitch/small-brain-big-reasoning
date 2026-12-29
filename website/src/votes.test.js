import assert from 'node:assert/strict'
import { test } from 'node:test'
import { AGREE, finalAnswer, sameAnswer, vote } from './votes.js'

test('finalAnswer takes the last ANSWER line', () => {
  assert.equal(finalAnswer('ANSWER: 3\nWait.\n**ANSWER: 4**'), '4')
  assert.equal(finalAnswer('**Answer:** cup**'), 'cup')
  assert.equal(finalAnswer('Final answer:\nANSWER: QQGGHH'), 'QQGGHH')
  assert.equal(finalAnswer('no result'), '')
})

test('three of five is not enough, four of five is', () => {
  assert.ok(vote(['a', 'a', 'a', 'b', 'c']).share < AGREE)
  assert.ok(vote(['a', 'A.', 'a', 'a', 'c']).share >= AGREE)
})

test('untrained votes count half', () => {
  assert.equal(vote(['a', 'a', 'b', 'c', 'd'], ['b', 'b', 'x', 'y', 'z']).answer, 'a')
  assert.equal(vote(['a', 'a', 'b', 'c', 'd'], ['b', 'b', 'b', 'y', 'z']).answer, 'b')
  assert.equal(vote(['', '', '', '', '']).answer, '')
})

test('sameAnswer ignores case and number format', () => {
  assert.ok(sameAnswer('36.00', '36') && sameAnswer('son', 'Son.'))
  assert.ok(!sameAnswer('', 'son') && !sameAnswer('ZJLTDT', 'UJPRDM'))
})
