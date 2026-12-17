/**
 * 日商簿記2級 独学テキスト インタラクティブ補助スクリプト (study-helper.js)
 * 1. 演習問題・解答の開閉トグル (.answer-toggle / .answer-body)
 * 2. index.html / 各章の学習進捗チェックリスト (localStorage)
 */
(function () {
  "use strict";

  var STORAGE_KEY = "boki2_textbook_progress_v1";

  function loadProgress() {
    try {
      var raw = window.localStorage.getItem(STORAGE_KEY);
      if (!raw) return {};
      var parsed = JSON.parse(raw);
      return parsed && typeof parsed === "object" ? parsed : {};
    } catch (e) {
      return {};
    }
  }

  function saveProgress(data) {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
    } catch (e) {
      // Ignore storage quota or private browsing errors
    }
  }

  function findAnswerBody(button) {
    var targetId = button.getAttribute("aria-controls") || button.getAttribute("data-target");
    if (targetId) {
      var byId = document.getElementById(targetId);
      if (byId) return byId;
    }

    var container = button.closest(".answer-item, .exercise-item");
    if (container) {
      var inside = container.querySelector(".answer-body");
      if (inside) return inside;
    }

    var next = button.nextElementSibling;
    if (next && next.classList.contains("answer-body")) {
      return next;
    }

    return null;
  }

  function setAnswerState(button, body, isOpen) {
    if (!body) return;
    if (isOpen) {
      body.classList.add("is-open");
      button.setAttribute("aria-expanded", "true");
      button.textContent = button.getAttribute("data-label-close") || "解答を隠す";
    } else {
      body.classList.remove("is-open");
      button.setAttribute("aria-expanded", "false");
      button.textContent = button.getAttribute("data-label-open") || "解答・解説を表示";
    }
  }

  function initAnswerToggles() {
    var buttons = document.querySelectorAll(".answer-toggle");
    buttons.forEach(function (button) {
      var body = findAnswerBody(button);
      if (!body) return;
      var initiallyOpen = body.classList.contains("is-open");
      setAnswerState(button, body, initiallyOpen);

      button.addEventListener("click", function () {
        var nextOpen = !body.classList.contains("is-open");
        setAnswerState(button, body, nextOpen);
      });
    });

    var toggleAllBtn = document.querySelector("#toggle-all-answers, .toggle-all-answers");
    if (toggleAllBtn) {
      toggleAllBtn.addEventListener("click", function () {
        var allButtons = document.querySelectorAll(".answer-toggle");
        var anyClosed = false;
        allButtons.forEach(function (btn) {
          var body = findAnswerBody(btn);
          if (body && !body.classList.contains("is-open")) {
            anyClosed = true;
          }
        });
        allButtons.forEach(function (btn) {
          var body = findAnswerBody(btn);
          setAnswerState(btn, body, anyClosed);
        });
        toggleAllBtn.textContent = anyClosed ? "すべての解答を隠す" : "すべての解答を表示";
      });
    }
  }

  function updateProgressUI(progress) {
    var checkboxes = document.querySelectorAll("input[type='checkbox'][data-chapter-id]");
    var total = checkboxes.length;
    if (total === 0) return;

    var done = 0;
    checkboxes.forEach(function (cb) {
      if (cb.checked) done += 1;
    });

    var pct = Math.round((done / total) * 100);

    var fill = document.getElementById("progress-bar-fill");
    if (fill) {
      fill.style.width = pct + "%";
    }

    var countEl = document.getElementById("progress-count");
    if (countEl) {
      countEl.textContent = done + " / " + total;
    }

    var pctEl = document.getElementById("progress-percent");
    if (pctEl) {
      pctEl.textContent = pct + "%";
    }

    // Update optional per-part counters
    var partCounters = document.querySelectorAll("[data-part-counter]");
    partCounters.forEach(function (counter) {
      var partId = counter.getAttribute("data-part-counter");
      var partCbs = document.querySelectorAll(
        "input[type='checkbox'][data-chapter-id][data-part='" + partId + "']"
      );
      var partDone = 0;
      partCbs.forEach(function (cb) {
        if (cb.checked) partDone += 1;
      });
      counter.textContent = partDone + " / " + partCbs.length + " 完了";
    });
  }

  function initProgressChecklist() {
    var progress = loadProgress();
    var checkboxes = document.querySelectorAll("input[type='checkbox'][data-chapter-id]");

    checkboxes.forEach(function (cb) {
      var id = cb.getAttribute("data-chapter-id");
      cb.checked = Boolean(progress[id]);

      cb.addEventListener("change", function () {
        var current = loadProgress();
        if (cb.checked) {
          current[id] = true;
        } else {
          delete current[id];
        }
        saveProgress(current);
        updateProgressUI(current);
      });
    });

    updateProgressUI(progress);

    var resetBtn = document.getElementById("reset-progress");
    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        saveProgress({});
        checkboxes.forEach(function (cb) {
          cb.checked = false;
        });
        updateProgressUI({});
      });
    }

    // Chapter-page complete toggle button support
    var chapterCompleteBtns = document.querySelectorAll("[data-mark-complete]");
    chapterCompleteBtns.forEach(function (btn) {
      var id = btn.getAttribute("data-mark-complete");
      var syncBtn = function () {
        var current = loadProgress();
        var done = Boolean(current[id]);
        btn.setAttribute("aria-pressed", done ? "true" : "false");
        btn.textContent = done ? "✓ 学習完了済み（クリックで解除）" : "この章を学習完了にする";
      };
      syncBtn();
      btn.addEventListener("click", function () {
        var current = loadProgress();
        if (current[id]) {
          delete current[id];
        } else {
          current[id] = true;
        }
        saveProgress(current);
        syncBtn();
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initAnswerToggles();
    initProgressChecklist();
  });
})();
