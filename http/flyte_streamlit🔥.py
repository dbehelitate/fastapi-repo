# /// script
# requires-python = ">=3.12"
# dependencies = [
#    "flyte>=2.0.0b52",
#    "streamlit",
# ]
# ///

import pathlib
import streamlit as st
import flyte
import flyte.app

def main():
    st.set_page_config(page_title="Simple Streamlit App", page_icon="🚀")

    st.title("streamlit🔥 vs streamshit 💩!")
    st.write("This is a simple app.")

    name = st.text_input("Hell World")
    st.write(f"Ciao, {name}!")

    if st.button("Click$"):
        st.balloons()
        st.success("You got 0 likes")

file_name = pathlib.Path(__file__).name

app_env = flyte.app.AppEnvironment(
    name="streamlit-app",
    image=flyte.Image.from_debian_base(python_version=(3, 12)).with_pip_packages(
        "streamlit==1.41.1"),
    args=["streamlit", "run", file_name, "--server.port", "8080", "--", "--server"],
    port=8000,
    resources=flyte.Resources(cpu="1", memory="1Gi"),
    requires_auth=False,
)

if __name__ == "__main__":
    import sys

    if "--server" in sys.argv:
        main()
        print(f"streamshit 💩")
    else:
        flyte.init_from_config(root_dir=pathlib.Path(__file__).parent)
        app = flyte.serve(app_env)
        print(f"Streamlit 🔥")
