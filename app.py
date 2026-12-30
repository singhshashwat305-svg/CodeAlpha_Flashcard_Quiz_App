import json
import random
from pathlib import Path

import streamlit as st

DATA_FILE = Path(__file__).with_name("flashcards.json")

DEFAULT_CARDS = [
    {
        "question": "What is Python?",
        "answer": "Python is a high-level, interpreted, general-purpose programming language."
    },
    {
        "question": "What does CPU stand for?",
        "answer": "CPU stands for Central Processing Unit."
    },
    {
        "question": "What is a list in Python?",
        "answer": "A list is an ordered, mutable collection that can store multiple items."
    },
]


def load_cards():
    """Load flashcards from JSON, or create the starter cards if needed."""
    if not DATA_FILE.exists():
        save_cards(DEFAULT_CARDS)
        return DEFAULT_CARDS.copy()

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            cards = json.load(file)

        if isinstance(cards, list) and all(
            isinstance(card, dict)
            and isinstance(card.get("question"), str)
            and isinstance(card.get("answer"), str)
            for card in cards
        ):
            return cards

    except (OSError, json.JSONDecodeError):
        pass

    # Recover safely if the JSON file is empty or invalid.
    save_cards(DEFAULT_CARDS)
    return DEFAULT_CARDS.copy()


def save_cards(cards):
    """Save flashcards beside app.py."""
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(cards, file, indent=2, ensure_ascii=False)


st.set_page_config(
    page_title="Flashcard Quiz | CodeAlpha",
    page_icon="🧠",
    layout="centered",
)

if "cards" not in st.session_state:
    st.session_state.cards = load_cards()

if "current_index" not in st.session_state:
    st.session_state.current_index = 0

if "answer_visible" not in st.session_state:
    st.session_state.answer_visible = False

cards = st.session_state.cards

# Keep the selected index valid if a card was deleted.
if cards:
    st.session_state.current_index = min(
        st.session_state.current_index, len(cards) - 1
    )
else:
    st.session_state.current_index = 0

st.title("🧠 Flashcard Quiz")
st.caption("Learn something new, one card at a time.")

study_tab, manage_tab = st.tabs(["📖 Study", "✏️ Manage Cards"])

with study_tab:
    if not cards:
        st.info("You do not have any flashcards yet. Add one in the Manage Cards tab.")
    else:
        total = len(cards)
        index = st.session_state.current_index
        card = cards[index]

        st.progress((index + 1) / total)
        st.caption(f"CARD {index + 1} OF {total}")

        with st.container(border=True):
            if st.session_state.answer_visible:
                st.subheader("ANSWER")
                st.write(card["answer"])
            else:
                st.subheader("QUESTION")
                st.write(card["question"])

        if st.button(
            "🙈 Hide Answer" if st.session_state.answer_visible else "👀 Show Answer",
            use_container_width=True,
        ):
            st.session_state.answer_visible = not st.session_state.answer_visible
            st.rerun()

        previous_col, shuffle_col, next_col = st.columns(3)

        with previous_col:
            if st.button("← Previous", use_container_width=True, disabled=total < 2):
                st.session_state.current_index = (index - 1) % total
                st.session_state.answer_visible = False
                st.rerun()

        with shuffle_col:
            if st.button("🔀 Shuffle", use_container_width=True, disabled=total < 2):
                choices = [number for number in range(total) if number != index]
                st.session_state.current_index = random.choice(choices)
                st.session_state.answer_visible = False
                st.rerun()

        with next_col:
            if st.button("Next →", use_container_width=True, disabled=total < 2):
                st.session_state.current_index = (index + 1) % total
                st.session_state.answer_visible = False
                st.rerun()

with manage_tab:
    st.subheader("Add a flashcard")

    with st.form("add_flashcard_form", clear_on_submit=True):
        new_question = st.text_area("Question", placeholder="Write your question here...")
        new_answer = st.text_area("Answer", placeholder="Write the answer here...")
        add_clicked = st.form_submit_button("➕ Add Flashcard", use_container_width=True)

    if add_clicked:
        if new_question.strip() and new_answer.strip():
            cards.append({
                "question": new_question.strip(),
                "answer": new_answer.strip(),
            })
            save_cards(cards)
            st.session_state.current_index = len(cards) - 1
            st.session_state.answer_visible = False
            st.success("Flashcard added.")
            st.rerun()
        else:
            st.error("Please enter both a question and an answer.")

    st.divider()
    st.subheader("Edit or delete a flashcard")

    if not cards:
        st.info("There are no flashcards to edit or delete.")
    else:
        selected_index = st.selectbox(
            "Choose a flashcard",
            options=list(range(len(cards))),
            format_func=lambda i: f"{i + 1}. {cards[i]['question'][:60]}",
        )
        selected_card = cards[selected_index]

        with st.form("edit_flashcard_form"):
            edited_question = st.text_area(
                "Edit question",
                value=selected_card["question"],
                key=f"edit_question_{selected_index}",
            )
            edited_answer = st.text_area(
                "Edit answer",
                value=selected_card["answer"],
                key=f"edit_answer_{selected_index}",
            )
            save_clicked = st.form_submit_button("💾 Save Changes", use_container_width=True)

        if save_clicked:
            if edited_question.strip() and edited_answer.strip():
                cards[selected_index] = {
                    "question": edited_question.strip(),
                    "answer": edited_answer.strip(),
                }
                save_cards(cards)
                st.success("Flashcard updated.")
                st.rerun()
            else:
                st.error("Question and answer cannot be empty.")

        if st.button("🗑️ Delete Selected Flashcard", use_container_width=True):
            cards.pop(selected_index)
            save_cards(cards)
            st.session_state.current_index = min(
                st.session_state.current_index, max(0, len(cards) - 1)
            )
            st.session_state.answer_visible = False
            st.success("Flashcard deleted.")
            st.rerun()

st.divider()
st.caption("CodeAlpha App Development Internship · Flashcard Quiz App")
