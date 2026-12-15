import { describe, expect, it } from 'vitest';
import { whyLocked } from './Prescan';

describe('만들기 단추가 잠긴 까닭', () => {
  const ok = { loaded: true, running: false, sending: false, missing: 0, file: true, name: 'site1' };
  it('다 갖춰지면 잠기지 않고, 아니면 까닭을 적는다', () => {
    expect(whyLocked(ok)).toBeNull();
    expect(whyLocked({ ...ok, file: false })).toContain('영상');
    expect(whyLocked({ ...ok, name: '한글' })).toContain('이름');
    expect(whyLocked({ ...ok, running: true })).toContain('만드는 중');
    expect(whyLocked({ ...ok, missing: 1, file: false })).toContain('모자란');
  });
});
