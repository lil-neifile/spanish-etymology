
import os
import sys
import logging
from subprocess import run
from functools import lru_cache
from pathlib import Path

import streamlit as st

# Allow direct script execution (python src/main.py) by adding project root to sys.path.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
	sys.path.insert(0, str(PROJECT_ROOT))

from src.groq_connector import GroqLLM
from src.service import run_pipeline_sync


STREAMLIT_CHILD_ENV = "SPANISH_ETYMOLOGY_STREAMLIT_CHILD"


def configure_logging() -> None:
	log_level_name = os.getenv("ETYMOLOGY_LOG_LEVEL", "INFO").upper()
	log_level = getattr(logging, log_level_name, logging.INFO)
	logging.basicConfig(
		level=log_level,
		format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
	)


@lru_cache(maxsize=1)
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


def cli_app():
	word = input("Enter a Spanish word: ").strip()
	if not word:
		print("Please provide a non-empty word.")
		return

	result = run_pipeline_sync(word=word, llm=GroqLLM())
	print(f"\nWord: {result.word}")
	print("\nDefinitions:")
	for item in result.meaning:
		print(f"- {item}")
	print("\nTranslations:")
	for item in result.translation:
		print(f"- {item}")
	print(f"\nSpanish etymology: {result.spanish_etymology or 'N/A'}")

	if result.is_false_friend:
		print("\nFalse friend:")
		print(f"- English false friend: {result.false_friend}")
		print(f"- Common origin: {result.common_origin_etymology or 'N/A'}")
		print(f"- English divergence: {result.english_divergence or 'N/A'}")
		print(f"- Spanish divergence: {result.spanish_divergence or 'N/A'}")

	print(f"\nMnemonic: {result.mnemonics}")
	if result.warnings:
		print("\nWarnings:")
		for warning in result.warnings:
			print(f"- {warning}")


def is_streamlit_runtime() -> bool:
	try:
		from streamlit.runtime.scriptrunner import get_script_run_ctx

		if get_script_run_ctx() is not None:
			return True
	except Exception:
		pass

	argv0 = Path(sys.argv[0]).name.lower() if sys.argv else ""
	if "streamlit" in argv0:
		return True
	return any(key.startswith("STREAMLIT_") for key in os.environ)


if __name__ == "__main__":
	configure_logging()
	logging.getLogger(__name__).info("Starting Spanish Etymology Coach entrypoint")

	if "--cli" in sys.argv:
		cli_app()
	elif is_streamlit_runtime():
		app()
	else:
		# Launch exactly one streamlit process when starting via `python src/main.py`.
		if os.environ.get(STREAMLIT_CHILD_ENV) == "1":
			app()
		else:
			print("Launching Streamlit web UI...")
			child_env = os.environ.copy()
			child_env[STREAMLIT_CHILD_ENV] = "1"
			run(
				[
					sys.executable,
					"-m",
					"streamlit",
					"run",
					str(Path(__file__).resolve()),
				],
				check=True,
				env=child_env,
			)
