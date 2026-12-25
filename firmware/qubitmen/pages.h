// The text screens: birth card, questions, answers, scores.
#pragma once
#include <stdio.h>
#include <string.h>
#include "game.h"
#include "screen.h"

inline void showNames(char* out, size_t size, uint8_t mask) {  // "Ally and Bo"
  out[0] = 0;
  for (uint8_t i = 0; i < 3; i++) {
    if (!(mask >> i & 1)) continue;
    if (out[0]) strncat(out, " and ", size - strlen(out) - 1);
    strncat(out, BOT_NAMES[i], size - strlen(out) - 1);
  }
}

inline void drawNote(Screen& screen, const char* line1, const char* line2) {
  if (strlen(line1) == 1) { screen.big(line1, 26); screen.small(line2, 57); }
  else { screen.medium(line1, 22); screen.small(line2, 47); }
}

// Three pages, one after the other. Returns false when all were shown.
inline bool drawBirthCard(Screen& screen, uint8_t me, uint32_t age) {
  const QmCard& c = QM_CARDS[me];
  char a[24], b[24];
  uint32_t page = age / 4500;
  if (page == 0) {
    screen.medium(BOT_NAMES[me], 12);
    screen.small(QM_IS_REAL ? "born on chip" : "born in a computer", 29);
    screen.small(c.chip, 41);
    snprintf(a, sizeof a, "qubit %d", c.qubit);
    screen.small(a, 56);
  } else if (page == 1) {
    snprintf(a, sizeof a, "T1 %.0f us", c.t1_us);
    snprintf(b, sizeof b, "T2 %.0f us", c.t2_us);
    screen.medium(a, 12);
    screen.medium(b, 31);
    snprintf(a, sizeof a, "reads wrong %.1f%%", c.readout_error * 100);
    screen.small(a, 53);
  } else if (page == 2) {
    screen.small(QM_IS_REAL ? "REAL chip results" : "SIMULATED results", 7);
    screen.small(QM_BACKEND, 21);
    screen.text(QM_JOB, 36, u8g2_font_5x8_tf);
    screen.small(QM_DATE, 57);
  }
  return page < 3;
}

// `age` is how long this phase is on the screen already.
// Eve is too small for a pad on her front: her second pad is on her right side.
inline const char* secondPad(uint8_t bot) { return bot == EVE ? "side" : "belly"; }

inline void drawGame(Screen& screen, Game& game, Face& face, uint8_t me, uint32_t now, uint32_t age) {
  char a[24], b[24];
  bool spy = game.mode == SPY, showFace = false;
  // Spy Check runs fast, so Ally and Bo keep one steady picture: question, answer, count.
  if (spy && me != EVE && game.playing() && !(game.phase == PH_READY && game.round == 0)) {
    snprintf(a, sizeof a, game.phase == PH_QUESTION ? "%c ?" : "%c %d", game.letter, game.answer);
    snprintf(b, sizeof b, "compared %d, wrong %d", game.score[0], game.score[1]);
    bool differ = game.phase == PH_RESULT && (game.outcome & OUT_COMPARED) && !(game.outcome & OUT_WIN);
    screen.big(a, 26);
    screen.small(differ ? "we differ!" : b, 57);
    return;
  }
  switch (game.phase) {
    case PH_MENU:
      screen.medium("Let's play", 12);
      screen.small("head: Mind-Meld", 36);
      snprintf(a, sizeof a, "%s: Spy Check", secondPad(me));
      screen.small(a, 53);
      break;
    case PH_READY:
      if (game.round > 0) showFace = true;
      else if (spy) {
        screen.medium("Spy Check", 12);
        if (me == EVE) {
          screen.small("Am I between them?", 34);
          screen.small(game.mustTap ? "head: no  side: yes" : "I am listening", 53);
        } else {
          screen.small("We make a secret key", 34);
          screen.small(game.present(EVE, now) ? "Eve, tap your answer" : "from paired results", 53);
        }
      } else if (game.mode == MELD_BOTS) {
        snprintf(a, sizeof a, "You got %d of %d", game.score[0], MELD_ROUNDS);
        screen.medium("Now we play", 20);
        screen.small(a, 46);
      } else if (game.mustTap) {
        screen.medium("You play first", 12);
        screen.small("Agree on a plan,", 34);
        screen.small("then tap my head", 50);
      } else {
        screen.medium("Ready", 20);
        screen.small("waiting for the rest", 46);
      }
      break;
    case PH_QUESTION:
    case PH_ANSWERED:
      if (spy) showFace = true;  // this is Eve, she only listens
      else if (game.phase == PH_ANSWERED && game.mode == MELD_PEOPLE) {
        screen.medium("Got it", 20);  // do not show the answer: the others could peek
        screen.small("waiting for the rest", 46);
      } else if (game.phase == PH_ANSWERED) {
        screen.big(game.answer ? "1" : "0", 28);
        screen.small("my answer", 57);
      } else if (game.mode == MELD_PEOPLE || age < 1000) {
        snprintf(a, sizeof a, "round %d of %d", game.round + 1, MELD_ROUNDS);
        snprintf(b, sizeof b, "%c", game.letter);
        screen.small(a, 6);
        screen.big(b, 31);
        snprintf(a, sizeof a, "head = 0   %s = 1", secondPad(me));
        screen.small(game.mode == MELD_PEOPLE ? a : "my question", 57);
      } else showFace = true;
      break;
    case PH_RESULT:
      if (spy || age < 1900) showFace = true;
      else {
        snprintf(a, sizeof a, "%d of %d", game.score[game.mode == MELD_BOTS], game.round + 1);
        screen.small(game.mode == MELD_BOTS ? "bots have won" : "people have won", 14);
        screen.medium(a, 38);
      }
      break;
    case PH_DONE:
      if (age < 2200) showFace = true;
      else if ((age - 2200) / 4500 % 2 == 0) {
        if (spy) {
          bool alarm = game.outcome & OUT_ALARM;
          snprintf(a, sizeof a, "%d of %d wrong", game.score[1], game.score[0]);
          screen.medium(alarm ? "Spy alert!" : "Key looks OK", 12);
          screen.small(a, 35);
          screen.small(alarm ? "key thrown away" : "no sign of a spy", 53);
        } else {
          snprintf(a, sizeof a, "People %d/%d", game.score[0], MELD_ROUNDS);
          snprintf(b, sizeof b, "Bots %d/%d", game.score[1], MELD_ROUNDS);
          screen.medium(a, 12);
          screen.medium(b, 32);
          screen.small("plans average <= 75%", 54);
        }
      } else if (game.repeating) {
        screen.medium("Refuel me", 12);
        screen.small("I ran out and repeat", 34);
        screen.small("old results", 50);
      } else {
        screen.small("Our answers are", 14);
        screen.medium(QM_IS_REAL ? "REAL" : "SIMULATED", 32);
        screen.small(QM_IS_REAL ? "stored chip results" : "not from a real chip", 52);
      }
      break;
    case PH_STOPPED:
      showNames(a, sizeof a, game.stopBots);
      if (game.stopReason == STOP_MISSING) { screen.medium("I need", 14); screen.medium(a, 36); }
      else if (game.stopReason == STOP_LOST) { screen.medium("I lost", 14); screen.medium(a, 36); }
      else if (game.stopReason == STOP_SLOW) { screen.medium("Too slow", 14); screen.small(a, 36); }
      else if (game.stopReason == STOP_DATA) {
        screen.medium("Not the same", 12);
        screen.small("Load the same results", 34);
        screen.small("into all three of us", 50);
      } else if (game.stopReason == STOP_TWIN) {
        screen.medium("Two of us", 12);
        screen.small("have the same name:", 34);
        screen.small(a, 50);
      } else screen.medium("Stopped", 32);
      break;
    default: showFace = true;
  }
  if (showFace) face.draw(screen, now);
}
