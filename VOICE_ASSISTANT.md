# Voice Assistant Feature - User Guide

## Overview

The Broker Copilot now includes a **Voice Assistant** feature that enables hands-free interaction with the QA component using speech-to-text input and text-to-speech output.

## Features

### 🎤 Voice Input (Speech-to-Text)
- Click the microphone button to start voice recording
- Speak your question naturally
- Question automatically submits when you stop speaking
- Real-time transcription displayed in input field

### 🔊 Voice Output (Text-to-Speech)
- Click the speaker button on any assistant response
- Listen to answers in natural voice
- Click stop button to end playback
- Visual indicator shows when speaking

## Browser Support

| Browser | Voice Input | Voice Output |
|---------|-------------|--------------|
| Chrome | ✅ Full | ✅ Full |
| Edge | ✅ Full | ✅ Full |
| Safari | ✅ Full | ✅ Full |
| Firefox | ⚠️ Limited | ✅ Full |
| IE | ❌ No | ❌ No |

## How to Use

### Voice Input

1. **Navigate to QA Assistant**
   ```
   http://localhost:3000/qa
   ```

2. **Start Voice Input**
   - Click the 🎤 microphone button
   - Button turns red and pulses while listening
   - Grant microphone permission if prompted

3. **Speak Your Question**
   - Speak clearly and naturally
   - Watch transcription appear in input field
   - Question auto-submits when you stop speaking

4. **Tips for Best Results**
   - Speak in a quiet environment
   - Use clear pronunciation
   - Pause briefly after finishing
   - Retry if transcription is incorrect

### Voice Output

1. **Wait for Response**
   - Assistant processes your question
   - Response appears in chat

2. **Listen to Response**
   - Click 🔊 speaker button on response
   - Button highlights blue while speaking
   - Audio plays through default speakers

3. **Control Playback**
   - Click ⏹️ to stop playback
   - Click 🔊 again to restart

## Permissions

### Microphone Access
- Required for voice input
- Browser will prompt on first use
- Click "Allow" to enable voice features
- Can be managed in browser settings

### HTTPS Requirement
- Voice features work on localhost
- Production deployment requires HTTPS
- HTTP sites cannot access microphone

## Technical Details

### Web Speech API
- Uses browser's native speech recognition
- No external API calls for voice processing
- All processing happens client-side
- Privacy-friendly implementation

### Voice Recognition Settings
```typescript
- Language: en-US (English)
- Continuous: false (single utterance)
- Interim Results: true (real-time)
- Max Alternatives: 1
```

### Text-to-Speech Settings
```typescript
- Rate: 1.0 (normal speed)
- Pitch: 1.0 (normal pitch)
- Volume: 1.0 (full volume)
- Language: en-US (English)
```

## Troubleshooting

### Voice Input Not Working

**Problem**: Microphone button doesn't appear
- **Solution**: Use Chrome, Edge, or Safari browser

**Problem**: "Microphone permission denied"
- **Solution**: Check browser settings → Site permissions → Microphone

**Problem**: Transcription is inaccurate
- **Solution**: 
  - Speak more clearly
  - Reduce background noise
  - Check microphone quality
  - Try typing instead

### Voice Output Not Working

**Problem**: No sound when clicking speaker
- **Solution**:
  - Check system volume
  - Check browser isn't muted
  - Try different browser

**Problem**: Voice sounds robotic
- **Solution**: This is normal for browser TTS

## Keyboard Shortcuts

Currently, voice features are activated via buttons only. Future enhancements could include:
- `Ctrl+M`: Toggle microphone
- `Ctrl+L`: Listen to last response
- `Esc`: Stop voice input/output

## Demo Tips

When demonstrating the voice assistant:

1. **Prepare Your Environment**
   - Quiet room
   - Good microphone
   - Test before recording

2. **Example Questions**
   ```
   "How many renewals expire in the next 30 days?"
   "What is the status of policy P001?"
   "Show me high priority policies"
   "Which clients need immediate attention?"
   ```

3. **Showcase Both Features**
   - Demonstrate voice input
   - Show voice output
   - Highlight visual feedback
   - Mention browser compatibility

## Future Enhancements

Potential improvements for voice assistant:

- **Voice Commands**: "Clear chat", "Show pipeline", etc.
- **Multi-language**: Support for other languages
- **Voice Biometrics**: User authentication
- **Emotion Detection**: Sentiment analysis
- **Background Noise Cancellation**: Better accuracy
- **Custom Wake Word**: "Hey Broker Copilot"
- **Conversation Export**: Save voice interactions

## Privacy & Security

### Data Handling
- ✅ No audio data sent to server
- ✅ All processing client-side
- ✅ No voice recordings stored
- ✅ Transcripts not logged
- ✅ GDPR compliant

### Best Practices
- Use in private environment
- Don't speak sensitive data aloud
- Review transcription before submit
- Clear chat after use

## API Documentation

### useVoiceRecognition Hook

```typescript
const {
  transcript,      // Current transcription
  isListening,     // Recording status
  startListening,  // Start recording
  stopListening,   // Stop recording
  resetTranscript, // Clear transcript
  isSupported,     // Browser support
  error           // Error message
} = useVoiceRecognition();
```

### useTextToSpeech Hook

```typescript
const {
  speak,          // Speak text
  stop,           // Stop speaking
  pause,          // Pause playback
  resume,         // Resume playback
  isSpeaking,     // Speaking status
  isPaused,       // Paused status
  isSupported     // Browser support
} = useTextToSpeech();
```

## Support

For issues or questions:
1. Check browser console for errors
2. Verify microphone permissions
3. Test in different browser
4. Review this documentation

## Credits

Built using:
- Web Speech API (Speech Recognition)
- Speech Synthesis API (Text-to-Speech)
- React Hooks for state management
- CSS animations for visual feedback

---

**Version**: 1.0  
**Last Updated**: December 6, 2025  
**Status**: Production Ready
