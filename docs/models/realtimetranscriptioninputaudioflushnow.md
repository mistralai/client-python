# RealtimeTranscriptionInputAudioFlushNow

Emit every word spoken so far without waiting for the transcription delay; the
stream goes on. Answered by `transcription.flush_done`. Unlike `input_audio.flush`,
which ends the segment.


## Fields

| Field                                        | Type                                         | Required                                     | Description                                  |
| -------------------------------------------- | -------------------------------------------- | -------------------------------------------- | -------------------------------------------- |
| `type`                                       | *Optional[Literal["input_audio.flush_now"]]* | :heavy_minus_sign:                           | N/A                                          |