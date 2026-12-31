---
title: "Speech"
description: "How the place that turns voice into text is chosen, and what happens once it is text."
---

<div class="points">

**Summary**

- Voice is turned into text in one of three places: the phone (default), an external service or an extension.
- Wherever it is recognized, it becomes the same `/speech_to_text`.
- Speech recognition works even with the LLM off.

</div>

## Overall flow

@fig-f40 shows the overall flow.

<pre class="mermaid">
flowchart LR
    v["Voice"] --&gt; w["Wake word or&lt;br/&gt;the Talk button"]
    w --&gt;|"Phone (default)"| p["Speech recognition in the phone"]
    w --&gt;|"External service"| c["Recording → server → transcription API"]
    w --&gt;|"Extension"| e["Recording /speech/audio → external program"]
    p --&gt; t["/speech_to_text"]
    c --&gt; t
    e --&gt; t
    t --&gt; n["Tell smabo-web and external programs"]
    t --&gt;|"When the LLM is on"| l["The LLM's conversation host"]
</pre>

: Overall flow {#fig-f40}

## Detailed flow

### Starting recognition

smabo-app finds the wake word with the on-device speech recognition (speech_to_text), matching variations such as different spellings.
What is said next is turned into text by the same recognition and sent on `/speech_to_text` (it can be checked in smabo-web).
The Talk button on the face screen also starts recognition.

### Where speech is recognized

Where speech is recognized is chosen in the phone's settings (Voice): the phone (default), an external service or an extension (the server's `GET/POST /speech/config`).
The language is `voice.stt_locale` wherever it is recognized.

When something other than the phone is chosen:

1. The speech is recorded (16 kHz mono, stopping after 1.5 seconds of silence).
2. The WAV is base64-encoded and sent on `/speech/audio`.
3. The server sends it to an external service. An extension returns it on `/speech_to_text` with the same `id`.

### Once it is text

Once it is text, the server sends it two ways: one is `/speech_to_text` (a notice to smabo-web and external programs), the other is the LLM's conversation host
(only when the LLM is on and the text was recognized in the chosen place). Speech recognition works whether the LLM is on or off.

### Also sending the recording out

"Audio data" under "Data to send" is for sending the recording out even when the phone does the recognition. The microphone can serve only one use at a time,
so after the recording is sent, the phone turns the same recording into text (Android 13 or later). On devices that cannot, text wins and the audio is not sent.

## Reading aloud

Reading aloud is requested with `/speech/say`, and the result comes back on `/speech/say/result` ([Commands with a result](/architecture/design/routing/#commands-with-a-result)).

## Related pages

- JSON examples: [Topics and messages](/architecture/design/topics/#face-and-voice)
- Sequence diagrams for each scene: [Guide flows (audio processing)](/architecture/design/guide-flows-basic/#audio-processing)
- How the LLM uses the text: [LLM and MCP](/architecture/design/llm/)
