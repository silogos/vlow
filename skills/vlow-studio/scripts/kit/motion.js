      const DUR = %%DUR%%, START = %%START%%, WORDS = %%WORDS%%, BLOCKS = %%BLOCKS%%, C = %%COLORS%%, SCREEN = [%%W%%, %%H%%]; /* SCREEN: [width, height] of the video. START: when this scene begins in the video, for things that run on from one scene to the next */
      let AREA = %%AREA%%; /* [width, height] of the picture area */
      /* how subtitle words enter; chosen with subtitle.motion in video.json */
      const WORD_IN = {
        bounce: [{ opacity: 0, y: 40, scale: 0.6 }, { opacity: 1, y: 0, scale: 1, duration: 0.24, ease: 'back.out(1.5)' }],
        soft: [{ opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.25, ease: 'power2.out' }],
        instant: [{ opacity: 0 }, { opacity: 1, duration: 0.05, ease: 'none' }],
      }['%%MOTION%%'];
      const tl = gsap.timeline({ paused: true });
      const $ = (sel) => document.querySelector(sel);
      const find = (word, nth) => WORDS.filter((w) => w[0] === word.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ''))[(nth || 1) - 1];
      /* when a word starts / stops being spoken, in seconds since the scene started */
      const at = (word, nth) => find(word, nth)[1];
      const end = (word, nth) => find(word, nth)[2];
      /* basic motion */
      const enter = (sel, t) => tl.fromTo(sel, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.3, ease: 'power3.out' }, Math.max(0, t));
      const pop = (sel, t) => tl.fromTo(sel, { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.32, ease: 'back.out(2.5)' }, Math.max(0, t));
      const pulse = (sel, t, size) => tl.to(sel, { scale: size || 1.08, duration: 0.14, ease: 'power2.out', yoyo: true, repeat: 1 }, t);
      const hide = (sel, t) => tl.to(sel, { opacity: 0, duration: 0.2, ease: 'power1.in' }, t);
      const count = (sel, from, to, t0, t1, format) => {
        const el = $(sel), v = { n: from }, show = () => { el.textContent = format ? format(v.n) : Math.round(v.n); };
        show();
        tl.fromTo(v, { n: from }, { n: to, duration: Math.max(0.1, t1 - t0), ease: 'none', onUpdate: show }, t0);
      };

      BLOCKS.forEach(([t0, t1], i) => {
        const id = '#%%ID%%-kb' + i, next = BLOCKS[i + 1];
        tl.fromTo(id, { opacity: 0 }, { opacity: 1, duration: 0.05, ease: 'none' }, Math.max(0, t0 - 0.06));
        document.querySelectorAll(id + ' .w').forEach((el) => {
          const t = parseFloat(el.dataset.t);
          tl.fromTo(el, { ...WORD_IN[0] }, { ...WORD_IN[1] }, Math.max(0, t - 0.03));
          if (WORD_IN[0].scale && el.matches('.k, .g')) tl.to(el, { scale: 1.04, duration: 0.1, ease: 'power2.out', yoyo: true, repeat: 1 }, t + 0.3);
        });
        tl.to(id, { opacity: 0, duration: 0.08, ease: 'none' }, next ? Math.max(t0 + 0.1, next[0] - 0.14) : DUR - 0.15);
      });
