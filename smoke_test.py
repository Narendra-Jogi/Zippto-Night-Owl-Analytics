from streamlit.testing.v1 import AppTest
app = AppTest.from_file("app.py", default_timeout=150).run()
def check():
    assert not app.exception, [x.message for x in app.exception]
    assert not app.error, [x.value for x in app.error]
check()
assert len(app.radio[0].options)==8
assert "29,343" in str([m.value for m in app.markdown])
app.selectbox[0].select("Bengaluru").run()
check()
assert "10,070" in str([m.value for m in app.markdown])
app.selectbox[0].select("All").run()
for page in app.radio[0].options:
    app.radio[0].set_value(page).run()
    check()
    print(page, "OK")
    if page=="Unit economics":
        app.slider[1].set_value(100).run()
        check()
        assert "237,663" in app.metric[0].value
    if page=="Ask Owl":
        app.text_input[0].set_value("Which city has the lowest margin?").run()
        check()
        assert "Hyderabad" in str([m.value for m in app.markdown])