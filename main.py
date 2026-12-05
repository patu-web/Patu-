import json, os
import certifi
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.network.urlrequest import UrlRequest

# 1) Yahan apni API key daalo (console.anthropic.com se)
API_KEY = "YAHAN_APNI_KEY_DAALO"

# 2) Hindi/Gujarati dikhane ke liye font.ttf file repo me daalo (README dekho)
FONT = "font.ttf" if os.path.exists("font.ttf") else None

SYSTEM = ("Tumhara naam Patu hai. Tum ek smart AI assistant ho. "
          "User jis bhasha me baat kare (Hindi, English ya Gujarati) "
          "usi bhasha me chhota jawab do. Coding me madad karo.")


class Patu(App):
    def build(self):
        root = BoxLayout(orientation="vertical")
        kw = {"font_name": FONT} if FONT else {}
        self.out = Label(text="Patu: Namaste!\n", size_hint_y=None,
                         halign="left", valign="top", **kw)
        self.out.bind(
            width=lambda *a: setattr(self.out, "text_size", (self.out.width, None)),
            texture_size=lambda *a: setattr(self.out, "height", self.out.texture_size[1]))
        sv = ScrollView()
        sv.add_widget(self.out)
        self.inp = TextInput(size_hint_y=None, height=140, multiline=False, **kw)
        btn = Button(text="Bhejo", size_hint_y=None, height=140, **kw)
        btn.bind(on_press=self.send)
        root.add_widget(sv)
        root.add_widget(self.inp)
        root.add_widget(btn)
        self.history = []
        return root

    def send(self, *a):
        t = self.inp.text.strip()
        if not t:
            return
        self.inp.text = ""
        self.out.text += "\nAap: " + t + "\n"
        self.history.append({"role": "user", "content": t})
        body = json.dumps({
            "model": "claude-sonnet-5-5",
            "max_tokens": 1000,
            "system": SYSTEM,
            "messages": self.history,
        })
        UrlRequest("https://api.anthropic.com/v1/messages",
                   req_body=body,
                   req_headers={"x-api-key": API_KEY,
                                "anthropic-version": "2023-06-01",
                                "content-type": "application/json"},
                   ca_file=certifi.where(),
                   on_success=self.ok, on_failure=self.fail, on_error=self.fail)

    def ok(self, req, res):
        r = res["content"][0]["text"]
        self.history.append({"role": "assistant", "content": r})
        self.out.text += "Patu: " + r + "\n"

    def fail(self, req, res):
        if self.history:
            self.history.pop()
        self.out.text += "Patu: Error aaya (key ya internet check karo).\n"


Patu().run()
