from streamlit.testing.v1 import AppTest
app = AppTest.from_file("app.py", default_timeout=150).run()
def check():
    assert not app.exception, [x.message for x in app.exception]
    assert not app.error, [x.value for x in app.error]
check()
assert len(app.radio[0].options)==12
assert "29,343" in str([m.value for m in app.markdown])
assert any("Test paid nights" in m.value for m in app.markdown)
app.button[2].click().run()
check()
assert app.radio[0].value=="CFO Decision Lab"
app.radio[0].set_value("Overview").run()
check()
app.selectbox[0].select("Bengaluru").run()
check()
assert "10,070" in str([m.value for m in app.markdown])
assert not any("Test paid nights" in m.value for m in app.markdown)
app.selectbox[2].select(1).run()
check()
app.selectbox[2].select("All").run()
app.selectbox[0].select("All").run()
for page in app.radio[0].options:
    app.radio[0].set_value(page).run()
    check()
    print(page, "OK")
    if page=="CFO Decision Lab":
        assert "631,513.43" in app.metric[0].value and app.metric[5].value=="1 of 16"
        for strategy in ["Growth first","Profitability first","Custom"]:
            app.selectbox[0].select(strategy).run()
            check()
        assert "237,663.43" in app.metric[0].value
        app.multiselect[0].set_value([]).run()
        check()
        assert app.metric[3].value=="0"
        app.slider[-1].set_value(100).run()
        check()
        assert app.metric[0].value=="₹0.00"
    if page=="Data quality":
        assert any(h.value=="Numerical checks" for h in app.subheader)
        assert any("z_delivered" in c.value for c in app.code)
    if page=="Forecast":
        assert [m.value for m in app.metric]==["14,152","13,170 – 15,134","45.4 orders"]
        for city,orders in [("Bengaluru","4,892"),("Mumbai","4,444"),("Gurugram","2,476"),("Hyderabad","2,340"),("All cities","14,152")]:
            app.selectbox[0].select(city).run()
            check()
            assert app.metric[0].value==orders
        assert any("Do night buyers" in h.value for h in app.subheader)
    if page=="Fee experiment":
        assert not app.warning
        assert len(app.selectbox[0].options)==7
        app.selectbox[0].select("Night conversion (percentage points)").run()
        check()
        assert any("crosses zero" in s.value for s in app.caption)
    if page=="Unit economics":
        app.slider[1].set_value(100).run()
        check()
        assert "237,663" in app.metric[0].value
    if page=="Ask Owl":
        app.text_input[0].set_value("Which city has the lowest margin?").run()
        check()
        assert "Hyderabad" in str([m.value for m in app.markdown])
        app.text_input[0].set_value("What about Bengaluru?").run()
        check()
        assert "1.77" in str([m.value for m in app.markdown])
        app.text_input[0].set_value("Orders in Delhi").run()
        check()
        assert app.info
        app.button[-1].click().run()
        check()
        assert not app.session_state["owl_history"]
        app.button[2].click().run()
        check()
        assert "14.85%" in str([m.value for m in app.markdown])
    if page in ("Cohort retention","Customer segments"):
        assert app.metric[0].value == ("8,968" if page=="Cohort retention" else "42,000")
        app.selectbox[0].select("Mumbai").run()
        app.selectbox[1].select("free_delivery").run()
        check()
        assert int(app.metric[0].value.replace(",",""))>0
        if page=="Customer segments":
            assert app.metric[0].value=="6,387"
        app.selectbox[0].select("All").run()
        app.selectbox[1].select("Both").run()
        check()
    if page=="Store rankings":
        assert app.metric[0].value=="1 of 16" and app.metric[1].value=="SBEN01"
        app.selectbox[0].select("Mumbai").run()
        app.selectbox[1].select("CM per order").run()
        check()
        assert app.metric[0].value=="0 of 4" and app.metric[1].value=="SMUM02"
app.radio[0].set_value("Overview").run()
check()
assert "29,343" in str([m.value for m in app.markdown])
