import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:huchuan_ui/main.dart';

Map<String, dynamic> _state() => {
  'deviceName': 'Redmi Note 9 Pro',
  'receiverEnabled': true,
  'visibilityMode': 'timed',
  'visibilityRemainingSeconds': 593,
  'keepScreenOn': true,
  'transferDetails': false,
  'missingPermissions': 0,
  'mandatoryPermissionsMissing': false,
  'nearbyPermissionsMissing': false,
  'bluetoothEnabled': true,
  'wifiEnabled': true,
  'notificationsGranted': true,
  'batteryOptimizationExempt': true,
  'fullScreenIntentApplicable': true,
  'fullScreenIntentGranted': true,
  'versionName': '20261223',
};

Map<String, dynamic> _palettes({required bool night}) {
  const light = {
    'accent1': [
      0xFFFFFFFF,
      0xFFEEF0FF,
      0xFFD9E2FF,
      0xFFB3C6F9,
      0xFF7E90C0,
      0xFF6476A5,
      0xFF4B5D8B,
      0xFF334671,
      0xFF1B2F59,
      0xFF021943,
      0xFF000000,
    ],
    'accent2': [
      0xFFFFFFFF,
      0xFFEEF0FF,
      0xFFDCE2F9,
      0xFFC0C6DC,
      0xFF8A90A5,
      0xFF70778B,
      0xFF575E71,
      0xFF404659,
      0xFF2A3042,
      0xFF151B2C,
      0xFF000000,
    ],
    'accent3': [
      0xFFFFFFFF,
      0xFFF9ECFF,
      0xFFEFDBFF,
      0xFFD5BDEC,
      0xFF9E88B4,
      0xFF836E99,
      0xFF6A567F,
      0xFF513F66,
      0xFF3A284E,
      0xFF241338,
      0xFF000000,
    ],
    'neutral1': [
      0xFFFFFFFF,
      0xFFF1F0F6,
      0xFFE3E2E7,
      0xFFC7C6CB,
      0xFF909095,
      0xFF76777C,
      0xFF5E5E63,
      0xFF46464B,
      0xFF2F3035,
      0xFF1A1B20,
      0xFF000000,
    ],
    'neutral2': [
      0xFFFFFFFF,
      0xFFEFF0FB,
      0xFFE1E2ED,
      0xFFC5C6D0,
      0xFF8E909A,
      0xFF757780,
      0xFF5C5E67,
      0xFF44464F,
      0xFF2E3038,
      0xFF191B23,
      0xFF000000,
    ],
  };
  const dark = {
    'accent1': [
      0xFFFFFFFF,
      0xFFEEF0FF,
      0xFFD9E2FF,
      0xFFB8C6EE,
      0xFF8390B6,
      0xFF69769B,
      0xFF505E81,
      0xFF394668,
      0xFF223050,
      0xFF0B1A3A,
      0xFF000000,
    ],
    'accent2': [
      0xFFFFFFFF,
      0xFFEEF0FF,
      0xFFDCE2F9,
      0xFFC0C6DC,
      0xFF8A90A5,
      0xFF70778B,
      0xFF575E71,
      0xFF404659,
      0xFF2A3042,
      0xFF151B2C,
      0xFF000000,
    ],
    'accent3': [
      0xFFFFFFFF,
      0xFFF9ECFF,
      0xFFEFDBFF,
      0xFFD5BDEC,
      0xFF9E88B4,
      0xFF836E99,
      0xFF6A567F,
      0xFF513F66,
      0xFF3A284E,
      0xFF241338,
      0xFF000000,
    ],
    'neutral1': [
      0xFFFFFFFF,
      0xFFF1F0F6,
      0xFFE3E2E7,
      0xFFC7C6CB,
      0xFF909095,
      0xFF76777C,
      0xFF5E5E63,
      0xFF46464B,
      0xFF2F3035,
      0xFF1A1B20,
      0xFF000000,
    ],
    'neutral2': [
      0xFFFFFFFF,
      0xFFEFF0FB,
      0xFFE1E2ED,
      0xFFC5C6D0,
      0xFF8E909A,
      0xFF757780,
      0xFF5C5E67,
      0xFF44464F,
      0xFF2E3038,
      0xFF191B23,
      0xFF000000,
    ],
  };
  final source = night ? dark : light;
  final out = <String, dynamic>{};
  for (final entry in source.entries) {
    final map = <String, int>{};
    for (var i = 0; i < entry.value.length; i++) {
      map['${i * 100}'] = entry.value[i];
    }
    out[entry.key] = map;
  }
  return out;
}

Future<void> _loadFonts() async {
  Future<ByteData> bytes(String path) async {
    final data = await File(path).readAsBytes();
    return ByteData.view(data.buffer, data.offsetInBytes, data.lengthInBytes);
  }

  final roboto = FontLoader('Roboto')
    ..addFont(
      bytes(
        '/home/user/Doubao/chats/38460859258177026/ota-builder/work/huchuan-brand/fonts/huchuan-ui-preview.otf',
      ),
    );
  await roboto.load();
  final icons = FontLoader('MaterialIcons')
    ..addFont(
      bytes(
        '/home/user/Downloads/flutter/bin/cache/artifacts/material_fonts/MaterialIcons-Regular.otf',
      ),
    );
  await icons.load();
}

void main() {
  const channel = MethodChannel('dev.bluehouse.huchuan/native');

  testWidgets('main interface light and dark screenshots', (tester) async {
    await tester.runAsync(_loadFonts);
    tester.view.physicalSize = const Size(1080, 2400);
    tester.view.devicePixelRatio = 3.0;
    addTearDown(() {
      tester.view.reset();
      tester.platformDispatcher.clearPlatformBrightnessTestValue();
      TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
          .setMockMethodCallHandler(channel, null);
    });
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, (call) async {
          if (call.method == 'getState') return _state();
          if (call.method == 'getDynamicColors') {
            return _palettes(
              night:
                  tester.platformDispatcher.platformBrightness ==
                  Brightness.dark,
            );
          }
          return true;
        });

    for (final brightness in Brightness.values) {
      tester.platformDispatcher.platformBrightnessTestValue = brightness;
      const shotKey = Key('shot');
      await tester.pumpWidget(
        RepaintBoundary(
          key: shotKey,
          child: HuchuanApp(key: ValueKey(brightness)),
        ),
      );
      await tester.pumpAndSettle();
      final name = brightness == Brightness.light ? 'main-light' : 'main-dark';
      await expectLater(
        find.byKey(shotKey),
        matchesGoldenFile('../../huchuan-brand/previews/$name.png'),
      );
    }
  });
}
