
import streamlit as st

from src.groq_connector import GroqLLM
from src.service import run_pipeline_sync


@st.cache_resource
def get_llm() -> GroqLLM:
	return GroqLLM()


def render_result(word: str):
	llm = get_llm()
	result = run_pipeline_sync(word=word, llm=llm)

	st.subheader(f"Word: {result.word}")

	col1, col2 = st.columns(2)
	with col1:
		st.markdown("### Definitions")
		if result.meaning:
			for item in result.meaning:
				st.write(f"- {item}")
		else:
			st.write("No definition available.")

	with col2:
		st.markdown("### Translations")
		if result.translation:
			for item in result.translation:
				st.write(f"- {item}")
		else:
			st.write("No translation available.")

	st.markdown("### Spanish Etymology")
	st.write(result.spanish_etymology or "No etymology available.")

	if result.is_false_friend:
		st.markdown("### False Friend Alert")
		st.write(f"English false friend: {result.false_friend}")
		st.write(result.english_false_friend_etymology or "No English etymology available.")
		st.write(f"Common origin: {result.common_origin_etymology or 'N/A'}")
		st.write(f"English divergence: {result.english_divergence or 'N/A'}")
		st.write(f"Spanish divergence: {result.spanish_divergence or 'N/A'}")

	st.markdown("### Mnemonic")
	st.success(result.mnemonics)

	if result.warnings:
		st.markdown("### Warnings")
		for warning in result.warnings:
			st.warning(warning)

	st.caption("Sources: " + ", ".join(result.sources))


def app():
	st.set_page_config(page_title="Spanish Etymology Coach", page_icon=":book:", layout="centered")
	st.title("Spanish Etymology Coach")
	st.write("Learn Spanish words with meanings, etymology, false-friend checks, and mnemonics.")

	word = st.text_input("Enter a Spanish word", placeholder="ejemplo: actual")
	if st.button("Analyze", type="primary"):
		if not word.strip():
			st.error("Please enter a word.")
			return
		with st.spinner("Building your learning card..."):
			render_result(word.strip())


if __name__ == "__main__":
	app()
