import 'dart:io';

import 'package:audio_session/audio_session.dart' as audio_session;
import 'package:audioplayers/audioplayers.dart';
import 'package:http/http.dart' as http;
import 'package:path_provider/path_provider.dart';

import '../core/logger.dart';

class AudioService {
  final AudioPlayer _player = AudioPlayer();
  File? _currentFile;

  Stream<PlayerState> get stateStream => _player.onPlayerStateChanged;

  late final Stream<void> completionStream = _player.onPlayerStateChanged
      .where((s) => s == PlayerState.completed)
      .map((_) {});

  bool get isPlaying => _player.state == PlayerState.playing;

  AudioService() {
    _configureSession();
    _player.onPlayerStateChanged.listen((state) {
      if (state == PlayerState.completed) _deleteCurrent();
    });
  }

  Future<void> _configureSession() async {
    try {
      final session = await audio_session.AudioSession.instance;
      await session.configure(const audio_session.AudioSessionConfiguration(
        avAudioSessionCategory:
            audio_session.AVAudioSessionCategory.playback,
        avAudioSessionCategoryOptions:
            audio_session.AVAudioSessionCategoryOptions.allowBluetooth,
        avAudioSessionMode: audio_session.AVAudioSessionMode.defaultMode,
        avAudioSessionSetActiveOptions:
            audio_session.AVAudioSessionSetActiveOptions.none,
        androidAudioAttributes: audio_session.AndroidAudioAttributes(
          contentType: audio_session.AndroidAudioContentType.music,
          flags: audio_session.AndroidAudioFlags.none,
          usage: audio_session.AndroidAudioUsage.media,
        ),
        androidAudioFocusGainType:
            audio_session.AndroidAudioFocusGainType.gain,
        androidWillPauseWhenDucked: true,
      ));
    } catch (e) {
      AppLogger.warning('AudioSession configure failed: $e');
    }
  }

  void _deleteCurrent() {
    final file = _currentFile;
    _currentFile = null;
    if (file != null && file.existsSync()) {
      file.deleteSync();
    }
  }

  Future<void> playFromPath(String mp3Url) async {
    if (mp3Url.isEmpty) {
      AppLogger.warning('AudioService.play: mp3Url boş, atlanıyor');
      return;
    }
    try {
      AppLogger.info('AudioService.play');
      _deleteCurrent();

      final response = await http.get(Uri.parse(mp3Url));
      if (response.statusCode != 200) {
        throw HttpException('Invalid statusCode: ${response.statusCode}', uri: Uri.parse(mp3Url));
      }

      final dir = await getTemporaryDirectory();
      final filename = mp3Url.split('/').last;
      final file = File('${dir.path}/$filename');
      await file.writeAsBytes(response.bodyBytes);
      _currentFile = file;

      await _player.play(DeviceFileSource(file.path));
    } catch (e, st) {
      AppLogger.error('AudioService.play failed', e, st);
      rethrow;
    }
  }

  Future<void> pause() => _player.pause();
  Future<void> resume() => _player.resume();

  Future<void> stop() async {
    await _player.stop();
    _deleteCurrent();
  }

  void dispose() {
    _deleteCurrent();
    _player.dispose();
  }
}
