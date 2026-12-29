import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:huchuan_ui/main.dart';

Map<String, dynamic> state({bool enabled = true}) => {
  'deviceName': '我的 Redmi Note 9 Pro',
  'receiverEnabled': enabled,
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

/// 真机 ROM framework-res.apk（work/mu-test/fw/framework-res.apk）采样得到的
/// Android 系统动态调色板，键为 Android 原始档位 0..1000（0 = 最浅，1000 = 最深），
/// 与 HuchuanBridge.currentDynamicPalettes() 返回的格式一致。
Map<String, dynamic> frameworkResPalettes({bool night = false}) {
  if (night) {
    return {
      'accent1': {
        '0': 0xFFFFFFFF,
        '10': 0xFFFEFBFF,
        '50': 0xFFEEF0FF,
        '100': 0xFFD9E2FF,
        '200': 0xFFB8C6EE,
        '300': 0xFF9DABD1,
        '400': 0xFF8390B6,
        '500': 0xFF69769B,
        '600': 0xFF505E81,
        '700': 0xFF394668,
        '800': 0xFF223050,
        '900': 0xFF0B1A3A,
        '1000': 0xFF000000,
      },
      'accent2': {
        '0': 0xFFFFFFFF,
        '10': 0xFFFEFBFF,
        '50': 0xFFEEF0FF,
        '100': 0xFFDCE2F9,
        '200': 0xFFC0C6DC,
        '300': 0xFFA4ABC1,
        '400': 0xFF8A90A5,
        '500': 0xFF70778B,
        '600': 0xFF575E71,
        '700': 0xFF404659,
        '800': 0xFF2A3042,
        '900': 0xFF151B2C,
        '1000': 0xFF000000,
      },
      'accent3': {
        '0': 0xFFFFFFFF,
        '10': 0xFFFFFBFF,
        '50': 0xFFF9ECFF,
        '100': 0xFFEFDBFF,
        '200': 0xFFD5BDEC,
        '300': 0xFFB9A2D0,
        '400': 0xFF9E88B4,
        '500': 0xFF836E99,
        '600': 0xFF6A567F,
        '700': 0xFF513F66,
        '800': 0xFF3A284E,
        '900': 0xFF241338,
        '1000': 0xFF000000,
      },
      'neutral1': {
        '0': 0xFFFFFFFF,
        '10': 0xFFFEFBFF,
        '50': 0xFFF1F0F6,
        '100': 0xFFE3E2E7,
        '200': 0xFFC7C6CB,
        '300': 0xFFABABB0,
        '400': 0xFF909095,
        '500': 0xFF76777C,
        '600': 0xFF5E5E63,
        '700': 0xFF46464B,
        '800': 0xFF2F3035,
        '900': 0xFF1A1B20,
        '1000': 0xFF000000,
      },
      'neutral2': {
        '0': 0xFFFFFFFF,
        '10': 0xFFFEFBFF,
        '50': 0xFFEFF0FB,
        '100': 0xFFE1E2ED,
        '200': 0xFFC5C6D0,
        '300': 0xFFA9ABB5,
        '400': 0xFF8E909A,
        '500': 0xFF757780,
        '600': 0xFF5C5E67,
        '700': 0xFF44464F,
        '800': 0xFF2E3038,
        '900': 0xFF191B23,
        '1000': 0xFF000000,
      },
    };
  }
  return {
    'accent1': {
      '0': 0xFFFFFFFF,
      '10': 0xFFFEFBFF,
      '50': 0xFFEEF0FF,
      '100': 0xFFD9E2FF,
      '200': 0xFFB3C6F9,
      '300': 0xFF98AADC,
      '400': 0xFF7E90C0,
      '500': 0xFF6476A5,
      '600': 0xFF4B5D8B,
      '700': 0xFF334671,
      '800': 0xFF1B2F59,
      '900': 0xFF021943,
      '1000': 0xFF000000,
    },
    'accent2': {
      '0': 0xFFFFFFFF,
      '10': 0xFFFEFBFF,
      '50': 0xFFEEF0FF,
      '100': 0xFFDCE2F9,
      '200': 0xFFC0C6DC,
      '300': 0xFFA4ABC1,
      '400': 0xFF8A90A5,
      '500': 0xFF70778B,
      '600': 0xFF575E71,
      '700': 0xFF404659,
      '800': 0xFF2A3042,
      '900': 0xFF151B2C,
      '1000': 0xFF000000,
    },
    'accent3': {
      '0': 0xFFFFFFFF,
      '10': 0xFFFFFBFF,
      '50': 0xFFF9ECFF,
      '100': 0xFFEFDBFF,
      '200': 0xFFD5BDEC,
      '300': 0xFFB9A2D0,
      '400': 0xFF9E88B4,
      '500': 0xFF836E99,
      '600': 0xFF6A567F,
      '700': 0xFF513F66,
      '800': 0xFF3A284E,
      '900': 0xFF241338,
      '1000': 0xFF000000,
    },
    'neutral1': {
      '0': 0xFFFFFFFF,
      '10': 0xFFFEFBFF,
      '50': 0xFFF1F0F6,
      '100': 0xFFE3E2E7,
      '200': 0xFFC7C6CB,
      '300': 0xFFABABB0,
      '400': 0xFF909095,
      '500': 0xFF76777C,
      '600': 0xFF5E5E63,
      '700': 0xFF46464B,
      '800': 0xFF2F3035,
      '900': 0xFF1A1B20,
      '1000': 0xFF000000,
    },
    'neutral2': {
      '0': 0xFFFFFFFF,
      '10': 0xFFFEFBFF,
      '50': 0xFFEFF0FB,
      '100': 0xFFE1E2ED,
      '200': 0xFFC5C6D0,
      '300': 0xFFA9ABB5,
      '400': 0xFF8E909A,
      '500': 0xFF757780,
      '600': 0xFF5C5E67,
      '700': 0xFF44464F,
      '800': 0xFF2E3038,
      '900': 0xFF191B23,
      '1000': 0xFF000000,
    },
  };
}

double contrastRatio(Color a, Color b) {
  final la = a.computeLuminance();
  final lb = b.computeLuminance();
  return (math.max(la, lb) + 0.05) / (math.min(la, lb) + 0.05);
}

void main() {
  const channel = MethodChannel('dev.bluehouse.huchuan/native');

  void installMock({
    Map<String, dynamic>? palettes,
    Map<String, dynamic>? mockState,
  }) {
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, (call) async {
          if (call.method == 'getState') return mockState ?? state();
          if (call.method == 'getDynamicColors') return palettes;
          if (call.method == 'setReceiverEnabled') {
            return mockState ?? state(enabled: call.arguments as bool);
          }
          if (call.method == 'setVisibilityMode') return mockState ?? state();
          return true;
        });
  }

  setUp(() => installMock());

  tearDown(() {
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, null);
  });

  testWidgets('renders main workbench without overflow on phone width', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);

    await tester.pumpWidget(const HuchuanApp());
    await tester.pumpAndSettle();

    expect(find.text('互传'), findsWidgets);
    expect(find.text('系统内置 · 统一收发'), findsNothing);
    expect(find.textContaining('附近设备看到的本机名称'), findsNothing);
    expect(find.text('无需安装'), findsNothing);
    expect(find.text('照片、文档等'), findsNothing);
    expect(find.text('保留目录结构'), findsNothing);
    expect(find.textContaining('已停止接收'), findsNothing);
    expect(find.textContaining('附近设备可以发现'), findsNothing);
    expect(find.textContaining('保持开启'), findsNothing);
    expect(find.text('省电模式'), findsNothing);
    expect(find.text('持续可见'), findsNothing);
    expect(find.text('谁可以向我发送'), findsNothing);
    expect(find.textContaining('避免锁屏中断'), findsNothing);
    expect(find.textContaining('诊断信息'), findsNothing);
    expect(find.textContaining('互传系统组件'), findsNothing);
    expect(find.textContaining('兼容互传联盟'), findsNothing);
    expect(find.text('缺少附近设备权限'), findsNothing);
    expect(find.text('缺少附近设备权限，暂时无法搜索或接收文件'), findsNothing);
    expect(find.textContaining('暂时无法搜索或接收文件'), findsNothing);
    expect(find.byIcon(Icons.swap_horiz), findsNothing);
    expect(find.byIcon(Icons.folder_outlined), findsNothing);
    expect(find.byIcon(Icons.timer_outlined), findsNothing);
    expect(find.byIcon(Icons.light_mode_outlined), findsNothing);
    expect(find.byIcon(Icons.analytics_outlined), findsNothing);
    expect(find.text('发送文件'), findsOneWidget);
    expect(find.text('发送文件夹'), findsOneWidget);
    expect(find.text('接收文件'), findsOneWidget);
    expect(find.text('更多设置'), findsOneWidget);
    expect(find.text('始终可见'), findsOneWidget);
    expect(find.text('10 分钟'), findsOneWidget);
    expect(find.text('设备名称'), findsNothing);
    expect(find.text('保存位置'), findsNothing);
    expect(find.text('Download（固定，不可更改）'), findsNothing);
    expect(find.text('传输时保持屏幕常亮'), findsOneWidget);
    expect(find.text('显示传输详情'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('main workbench uses official Material 3 components', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);

    await tester.pumpWidget(const HuchuanApp());
    await tester.pumpAndSettle();

    expect(find.byType(Card), findsNWidgets(3));
    expect(find.text('互传联盟'), findsOneWidget);
    expect(find.text('谷歌互传'), findsOneWidget);
    expect(find.byType(MaterialBanner), findsNothing);
    expect(
      find.ancestor(of: find.text('发送文件'), matching: find.byType(FilledButton)),
      findsOneWidget,
    );
    expect(
      find.ancestor(
        of: find.text('发送文件夹'),
        matching: find.byType(FilledButton),
      ),
      findsOneWidget,
    );
    expect(find.byType(SwitchListTile), findsNWidgets(2));

    final heroContext = tester.element(
      find.ancestor(of: find.text('互传联盟'), matching: find.byType(Card)),
    );
    final heroShape =
        Theme.of(heroContext).cardTheme.shape! as RoundedRectangleBorder;
    expect(
      heroShape.borderRadius,
      BorderRadius.circular(HuchuanTokens.radiusMainCard),
    );
    final receiveContext = tester.element(
      find.ancestor(of: find.text('接收文件'), matching: find.byType(Card)),
    );
    final receiveShape =
        Theme.of(receiveContext).cardTheme.shape! as RoundedRectangleBorder;
    expect(
      receiveShape.borderRadius,
      BorderRadius.circular(HuchuanTokens.radiusCard),
    );

    final keepOnTile = tester.widget<SwitchListTile>(
      find.ancestor(
        of: find.text('传输时保持屏幕常亮'),
        matching: find.byType(SwitchListTile),
      ),
    );
    expect(keepOnTile.value, isTrue);
    expect(keepOnTile.title, isA<Text>());
    expect(keepOnTile.secondary, isA<Container>());
    expect(keepOnTile.onChanged, isNotNull);
    expect(tester.takeException(), isNull);
  });

  testWidgets('disabled receiver keeps core controls without old subtitles', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    installMock(mockState: state(enabled: false));

    await tester.pumpWidget(const HuchuanApp());
    await tester.pumpAndSettle();

    expect(find.text('互传'), findsWidgets);
    expect(find.text('接收已关闭'), findsOneWidget);
    expect(find.textContaining('已停止接收'), findsNothing);
    expect(find.text('接收文件'), findsOneWidget);
    expect(find.text('更多设置'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('switch keeps local thumb during native request', (tester) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    installMock(mockState: state(enabled: false));

    await tester.pumpWidget(const HuchuanApp());
    await tester.pumpAndSettle();

    final completer = Completer<Map<String, dynamic>>();
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, (call) async {
          if (call.method == 'setReceiverEnabled') return completer.future;
          return state(enabled: call.arguments == true);
        });

    await tester.tap(find.byType(Switch).first);
    await tester.pump();
    expect(
      tester.widget<Switch>(find.byType(Switch).first).value,
      isTrue,
    );

    completer.complete(state(enabled: true));
    await tester.pumpAndSettle();
    expect(
      tester.widget<Switch>(find.byType(Switch).first).value,
      isTrue,
    );
  });

  testWidgets('switch keeps local thumb when receiver is turned off', (tester) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    installMock(mockState: state(enabled: true));

    await tester.pumpWidget(const HuchuanApp());
    await tester.pumpAndSettle();

    final completer = Completer<Map<String, dynamic>>();
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, (call) async {
          if (call.method == 'setReceiverEnabled') return completer.future;
          return state(enabled: call.arguments == true);
        });

    await tester.tap(find.byType(Switch).first);
    await tester.pump();
    expect(
      tester.widget<Switch>(find.byType(Switch).first).value,
      isFalse,
    );
    expect(find.text('接收已关闭'), findsOneWidget);

    completer.complete(state(enabled: false));
    await tester.pumpAndSettle();
    expect(
      tester.widget<Switch>(find.byType(Switch).first).value,
      isFalse,
    );
  });

  testWidgets('always-visible mode keeps segmented control without hints', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    installMock(mockState: {...state(), 'visibilityMode': 'always'});

    await tester.pumpWidget(const HuchuanApp());
    await tester.pumpAndSettle();

    expect(find.text('接收中 · 附近可见'), findsOneWidget);
    expect(find.textContaining('保持开启'), findsNothing);
    expect(find.text('持续可见'), findsNothing);
    expect(find.text('始终可见'), findsOneWidget);
    expect(find.text('10 分钟'), findsOneWidget);
    expect(find.byType(SegmentedButton), findsNothing);
    final barFinder = find.ancestor(
      of: find.byKey(const ValueKey('visibility-tab-always')),
      matching: find.byType(TabBar),
    );
    expect(barFinder, findsOneWidget);
    final bar = tester.widget<TabBar>(barFinder);
    expect(bar.isScrollable, isFalse);
    expect(bar.indicatorWeight, 0);
    expect(bar.indicatorPadding, EdgeInsets.zero);
    expect(bar.dividerHeight, 0);
    expect(bar.splashFactory, NoSplash.splashFactory);
    expect(bar.overlayColor!.resolve(<WidgetState>{WidgetState.pressed}), Colors.transparent);
    expect(bar.overlayColor!.resolve(<WidgetState>{WidgetState.hovered}), Colors.transparent);
    expect(bar.overlayColor!.resolve(<WidgetState>{WidgetState.focused}), Colors.transparent);
    expect(bar.controller!.index, 0);
    expect(bar.tabs.length, 2);
    final indicator = bar.indicator! as BoxDecoration;
    expect(indicator.borderRadius, BorderRadius.circular(999));
    expect(
      tester.getSize(find.byKey(const ValueKey('visibility-tab-always'))).height,
      40,
    );
    expect(tester.takeException(), isNull);
  });

  testWidgets('top bar keeps only the title text', (tester) async {
    await tester.pumpWidget(const HuchuanApp());
    await tester.pumpAndSettle();

    final topBar = find.byKey(const Key('huchuan-top-bar'));
    expect(topBar, findsOneWidget);
    expect(
      find.descendant(of: topBar, matching: find.text('互传')),
      findsOneWidget,
    );
    expect(
      find.descendant(of: topBar, matching: find.byType(Icon)),
      findsNothing,
    );
  });

  testWidgets('compact permission banner keeps 14sp and 48dp action', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(320, 640);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    installMock(mockState: {...state(), 'mandatoryPermissionsMissing': true});

    await tester.pumpWidget(const HuchuanApp());
    await tester.pumpAndSettle();

    expect(find.text('缺少附近设备权限'), findsOneWidget);
    expect(find.text('去授权'), findsOneWidget);
    expect(find.textContaining('暂时无法搜索或接收文件'), findsNothing);
    expect(find.byType(MaterialBanner), findsOneWidget);
    final banner = tester.widget<MaterialBanner>(find.byType(MaterialBanner));
    expect(banner.leading, isA<Icon>());
    expect(banner.content, isA<Text>());
    expect(banner.actions, hasLength(1));
    expect(banner.backgroundColor, isNull);
    final bannerContext = tester.element(find.byType(MaterialBanner));
    final bannerTheme = Theme.of(bannerContext).bannerTheme;
    expect(
      bannerTheme.backgroundColor,
      Theme.of(bannerContext).colorScheme.errorContainer,
    );
    final button = find.ancestor(
      of: find.text('去授权'),
      matching: find.byType(FilledButton),
    );
    expect(tester.getSize(button).height, greaterThanOrEqualTo(48));
    expect(tester.takeException(), isNull);
  });

  testWidgets(
    'layout matrix has no overflow at 1.3 text scale in light and dark',
    (tester) async {
      addTearDown(() {
        tester.platformDispatcher.clearTextScaleFactorTestValue();
        tester.platformDispatcher.clearPlatformBrightnessTestValue();
        tester.view.reset();
      });

      for (final size in const [
        Size(320, 640),
        Size(360, 800),
        Size(412, 915),
        Size(800, 360),
        Size(1000, 900),
      ]) {
        for (final brightness in Brightness.values) {
          tester.view.physicalSize = size;
          tester.view.devicePixelRatio = 1.0;
          tester.platformDispatcher.textScaleFactorTestValue = 1.3;
          tester.platformDispatcher.platformBrightnessTestValue = brightness;
          installMock(
            mockState: {...state(), 'mandatoryPermissionsMissing': true},
            palettes: frameworkResPalettes(
              night: brightness == Brightness.dark,
            ),
          );
          await tester.pumpWidget(
            HuchuanApp(key: ValueKey('${size.width}-${brightness.name}')),
          );
          await tester.pumpAndSettle();
          expect(
            tester.takeException(),
            isNull,
            reason: 'overflow at $size / $brightness / 1.3x text',
          );
        }
      }
    },
  );

  testWidgets('all visible text is at least 14sp', (tester) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);

    await tester.pumpWidget(const HuchuanApp());
    await tester.pumpAndSettle();

    final textFinder = find.byType(Text);
    expect(textFinder, findsWidgets);
    for (final element in textFinder.evaluate()) {
      final widget = element.widget as Text;
      if ((widget.data ?? '').isEmpty) continue;
      final effective = DefaultTextStyle.of(element).style.merge(widget.style);
      expect(
        effective.fontSize,
        isNotNull,
        reason: 'fontSize missing for "${widget.data}"',
      );
      expect(
        effective.fontSize!,
        greaterThanOrEqualTo(14),
        reason: 'too small for "${widget.data}"',
      );
    }
  });

  testWidgets('tablet content is capped at 600dp and centred', (tester) async {
    tester.view.physicalSize = const Size(1000, 900);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);

    await tester.pumpWidget(const HuchuanApp());
    await tester.pumpAndSettle();

    final list = tester.widget<ListView>(find.byType(ListView));
    final padding = list.padding! as EdgeInsets;
    expect(padding.left, (1000 - 600) / 2);
    expect(padding.right, (1000 - 600) / 2);
    expect(tester.takeException(), isNull);
  });

  testWidgets(
    'Monet light scheme maps Android palette index to Material tone',
    (tester) async {
      installMock(palettes: frameworkResPalettes());
      await tester.pumpWidget(const HuchuanApp());
      await tester.pumpAndSettle();

      final scheme = Theme.of(tester.element(find.text('发送文件'))).colorScheme;
      expect(scheme.brightness, Brightness.light);
      // primary = accent1 tone 40（Android 档位 600），onSurface = neutral1 tone 10（档位 900）。
      expect(scheme.primary, const Color(0xFF4B5D8B));
      expect(scheme.onSurface, const Color(0xFF1A1B20));
      expect(scheme.primary.computeLuminance(), lessThan(0.25));
      expect(scheme.surface.computeLuminance(), greaterThan(0.85));
      expect(
        contrastRatio(scheme.onSurface, scheme.surface),
        greaterThanOrEqualTo(7.0),
      );
      expect(
        contrastRatio(scheme.onPrimary, scheme.primary),
        greaterThanOrEqualTo(4.5),
      );
    },
  );

  testWidgets('Monet dark scheme keeps light primary on dark surface', (
    tester,
  ) async {
    tester.platformDispatcher.platformBrightnessTestValue = Brightness.dark;
    addTearDown(tester.platformDispatcher.clearPlatformBrightnessTestValue);
    installMock(palettes: frameworkResPalettes(night: true));
    await tester.pumpWidget(const HuchuanApp());
    await tester.pumpAndSettle();

    final scheme = Theme.of(tester.element(find.text('发送文件'))).colorScheme;
    expect(scheme.brightness, Brightness.dark);
    // dark: primary = accent1 tone 80（Android 档位 200），surface = neutral1 tone 6，
    // onSurface = neutral1 tone 90（档位 100）。
    expect(scheme.primary, const Color(0xFFB8C6EE));
    expect(scheme.onSurface, const Color(0xFFE3E2E7));
    expect(scheme.primary.computeLuminance(), greaterThan(0.3));
    expect(scheme.surface.computeLuminance(), lessThan(0.05));
    expect(scheme.onSurface.computeLuminance(), greaterThan(0.6));
    expect(
      contrastRatio(scheme.onSurface, scheme.surface),
      greaterThanOrEqualTo(7.0),
    );
    expect(
      contrastRatio(scheme.onPrimary, scheme.primary),
      greaterThanOrEqualTo(4.5),
    );
  });
}
