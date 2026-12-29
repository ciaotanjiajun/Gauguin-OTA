import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

const MethodChannel _channel = MethodChannel('dev.bluehouse.huchuan/native');
const Color _fallbackSeed = Color(0xFF2F6BFF);

/// Shared layout, shape, type and brand tokens for every Huchuan surface.
class HuchuanTokens {
  const HuchuanTokens._();

  static const double grid = 4;
  static const double pageHorizontal = 20;
  static const double pageTop = 16;
  static const double pageBottom = 32;
  static const double cardGap = 16;
  static const double sectionGap = 24;
  static const double contentMaxWidth = 600;
  static const double minTouchTarget = 48;

  static const double radiusMainCard = 28;
  static const double radiusCard = 24;
  static const double radiusIconContainer = 14;
  static const double radiusSettingsIcon = 12;
  static const double radiusPill = 999;

  static const double titleSize = 24;
  static const double cardTitleSize = 16;
  static const double bodySize = 14;
  static const double statusSize = 14;
  static const double buttonSize = 14;

  static const double brandMarkSize = 44;
  static const double brandMarkRadius = brandMarkSize * 22.65 / 100;
  static const double brandGlyphMaxWidth = brandMarkSize * 0.50;
  /// 系统应用图标、通知图标与 QS 磁贴母版使用统一品牌色。
  static const Color brandBackground = Color(0xFFEADDFF);
  static const Color brandForeground = Color(0xFF625B71);
}

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const HuchuanApp());
}

class HuchuanApp extends StatefulWidget {
  const HuchuanApp({super.key});

  @override
  State<HuchuanApp> createState() => _HuchuanAppState();
}

class _HuchuanAppState extends State<HuchuanApp> {
  Map<String, dynamic>? _dynamicPalettes;

  @override
  void initState() {
    super.initState();
    _loadDynamicPalettes();
  }

  Future<void> _loadDynamicPalettes() async {
    try {
      final result = await _channel.invokeMapMethod<String, dynamic>(
        'getDynamicColors',
      );
      if (!mounted || result == null) return;
      setState(() => _dynamicPalettes = Map<String, dynamic>.from(result));
    } catch (_) {
      // Android 12 以下或宿主未提供时回退到 Material 3 默认种子色。
    }
  }

  ColorScheme? _dynamicScheme(Brightness brightness) {
    final palettes = _dynamicPalettes;
    if (palettes == null || palettes.isEmpty) return null;
    try {
      return _colorSchemeFromMonet(palettes, brightness);
    } catch (_) {
      return null;
    }
  }

  ThemeData _theme(Brightness brightness) {
    final scheme =
        _dynamicScheme(brightness) ??
        ColorScheme.fromSeed(seedColor: _fallbackSeed, brightness: brightness);
    final baseTextTheme = ThemeData(brightness: brightness, useMaterial3: true)
        .textTheme
        .apply(bodyColor: scheme.onSurface, displayColor: scheme.onSurface);
    final textTheme = baseTextTheme.copyWith(
      headlineSmall: baseTextTheme.headlineSmall?.copyWith(
        fontSize: HuchuanTokens.titleSize,
        height: 1.2,
      ),
      titleLarge: baseTextTheme.titleLarge?.copyWith(fontSize: 20),
      titleMedium: baseTextTheme.titleMedium?.copyWith(
        fontSize: HuchuanTokens.cardTitleSize,
      ),
      titleSmall: baseTextTheme.titleSmall?.copyWith(
        fontSize: HuchuanTokens.cardTitleSize,
      ),
      bodyLarge: baseTextTheme.bodyLarge?.copyWith(fontSize: 16),
      bodyMedium: baseTextTheme.bodyMedium?.copyWith(
        fontSize: HuchuanTokens.bodySize,
      ),
      bodySmall: baseTextTheme.bodySmall?.copyWith(
        fontSize: HuchuanTokens.bodySize,
      ),
      labelLarge: baseTextTheme.labelLarge?.copyWith(
        fontSize: HuchuanTokens.buttonSize,
      ),
      labelMedium: baseTextTheme.labelMedium?.copyWith(
        fontSize: HuchuanTokens.statusSize,
      ),
      labelSmall: baseTextTheme.labelSmall?.copyWith(
        fontSize: HuchuanTokens.bodySize,
      ),
    );
    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      brightness: brightness,
      scaffoldBackgroundColor: scheme.surface,
      splashFactory: InkSparkle.splashFactory,
      textTheme: textTheme,
      cardTheme: CardThemeData(
        elevation: 0,
        margin: EdgeInsets.zero,
        color: scheme.surfaceContainerLow,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(HuchuanTokens.radiusCard),
          side: BorderSide(
            color: scheme.outlineVariant.withValues(alpha: 0.55),
            width: 0.8,
          ),
        ),
      ),
      chipTheme: ChipThemeData(
        brightness: brightness,
        backgroundColor: scheme.secondaryContainer,
        disabledColor: scheme.secondaryContainer,
        selectedColor: scheme.secondaryContainer,
        surfaceTintColor: Colors.transparent,
        labelStyle: textTheme.labelMedium?.copyWith(
          color: scheme.onSecondaryContainer,
          fontWeight: FontWeight.w600,
        ),
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
        labelPadding: EdgeInsets.zero,
        side: BorderSide.none,
        shape: const StadiumBorder(),
        showCheckmark: false,
        elevation: 0,
        pressElevation: 0,
      ),
      bannerTheme: MaterialBannerThemeData(
        backgroundColor: scheme.errorContainer,
        surfaceTintColor: Colors.transparent,
        elevation: 0,
        padding: const EdgeInsets.fromLTRB(12, 8, 8, 8),
        leadingPadding: const EdgeInsets.only(right: 8),
        contentTextStyle: textTheme.bodyMedium?.copyWith(
          color: scheme.onErrorContainer,
          fontWeight: FontWeight.w600,
        ),
      ),
      listTileTheme: ListTileThemeData(
        contentPadding: const EdgeInsets.fromLTRB(16, 4, 12, 4),
        horizontalTitleGap: 12,
        minVerticalPadding: 4,
        titleTextStyle: textTheme.titleMedium?.copyWith(
          color: scheme.onSurface,
          fontWeight: FontWeight.w600,
        ),
      ),
      dialogTheme: DialogThemeData(
        backgroundColor: scheme.surfaceContainerHigh,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(HuchuanTokens.radiusMainCard),
        ),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          minimumSize: const Size(0, HuchuanTokens.minTouchTarget),
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          tapTargetSize: MaterialTapTargetSize.padded,
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          minimumSize: const Size(0, HuchuanTokens.minTouchTarget),
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          tapTargetSize: MaterialTapTargetSize.padded,
        ),
      ),
      switchTheme: SwitchThemeData(
        thumbColor: WidgetStateProperty.resolveWith(
          (states) =>
              states.contains(WidgetState.selected) ? scheme.onPrimary : null,
        ),
        trackColor: WidgetStateProperty.resolveWith(
          (states) =>
              states.contains(WidgetState.selected) ? scheme.primary : null,
        ),
      ),
      snackBarTheme: SnackBarThemeData(
        contentTextStyle: textTheme.bodyMedium?.copyWith(
          color: scheme.onInverseSurface,
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: '互传',
      debugShowCheckedModeBanner: false,
      theme: _theme(Brightness.light),
      darkTheme: _theme(Brightness.dark),
      themeMode: ThemeMode.system,
      home: const HomePage(),
    );
  }
}

ColorScheme _colorSchemeFromMonet(
  Map<String, dynamic> raw,
  Brightness brightness,
) {
  final light = brightness == Brightness.light;
  Map<int, int> parse(String name) {
    final map = raw[name];
    if (map is! Map) return const {};
    final out = <int, int>{};
    map.forEach((key, value) {
      // Android exposes system_accent*/neutral* as 0..1000 (0 = lightest, 1000 = darkest),
      // while Material tonal palette is 0 = darkest .. 100 = lightest.
      final idx = int.tryParse(key.toString());
      if (idx != null && value is num) out[100 - idx ~/ 10] = value.toInt();
    });
    return out;
  }

  final accent1 = parse('accent1');
  final accent2 = parse('accent2');
  final accent3 = parse('accent3');
  final neutral1 = parse('neutral1');
  final neutral2 = parse('neutral2');
  if (accent1.isEmpty || neutral1.isEmpty || neutral2.isEmpty) {
    throw StateError('incomplete Monet palette');
  }

  Color pick(Map<int, int> palette, int tone, [Map<int, int>? fallback]) {
    final source = palette.isNotEmpty ? palette : (fallback ?? palette);
    final keys = source.keys.toList()..sort();
    if (keys.isEmpty) return const Color(0xFF777777);
    if (source.containsKey(tone)) return Color(source[tone]!);
    int? lower;
    int? upper;
    for (final key in keys) {
      if (key <= tone) lower = key;
      if (key >= tone) {
        upper = key;
        break;
      }
    }
    if (lower == null) return Color(source[keys.first]!);
    if (upper == null) return Color(source[keys.last]!);
    if (lower == upper) return Color(source[lower]!);
    final t = (tone - lower) / (upper - lower);
    return Color.lerp(Color(source[lower]!), Color(source[upper]!), t)!;
  }

  Color a1(int tone) => pick(accent1, tone);
  Color a2(int tone) =>
      pick(accent2.isEmpty ? accent1 : accent2, tone, accent1);
  Color a3(int tone) =>
      pick(accent3.isEmpty ? accent1 : accent3, tone, accent1);
  Color n1(int tone) => pick(neutral1, tone);
  Color n2(int tone) =>
      pick(neutral2.isEmpty ? neutral1 : neutral2, tone, neutral1);

  final primary = a1(light ? 40 : 80);
  final primaryContainer = a1(light ? 90 : 30);
  final secondary = a2(light ? 40 : 80);
  final secondaryContainer = a2(light ? 90 : 30);
  final tertiary = a3(light ? 40 : 80);
  final tertiaryContainer = a3(light ? 90 : 30);
  final surface = n1(light ? 98 : 6);
  final onSurface = n1(light ? 10 : 90);
  final onSurfaceVariant = n2(light ? 30 : 80);
  final error = light ? const Color(0xFFBA1A1A) : const Color(0xFFFFB4AB);
  final onError = light ? Colors.white : const Color(0xFF690005);
  final errorContainer = light
      ? const Color(0xFFFFDAD6)
      : const Color(0xFF93000A);
  final onErrorContainer = light
      ? const Color(0xFF410002)
      : const Color(0xFFFFDAD6);
  final inverseSurface = n1(light ? 20 : 90);
  final inverseOnSurface = n1(light ? 95 : 20);
  final inversePrimary = a1(light ? 80 : 40);
  final surfaceTint = primary;

  return ColorScheme(
    brightness: brightness,
    primary: primary,
    onPrimary: a1(light ? 100 : 20),
    primaryContainer: primaryContainer,
    onPrimaryContainer: a1(light ? 10 : 90),
    secondary: secondary,
    onSecondary: a2(light ? 100 : 20),
    secondaryContainer: secondaryContainer,
    onSecondaryContainer: a2(light ? 10 : 90),
    tertiary: tertiary,
    onTertiary: a3(light ? 100 : 20),
    tertiaryContainer: tertiaryContainer,
    onTertiaryContainer: a3(light ? 10 : 90),
    error: error,
    onError: onError,
    errorContainer: errorContainer,
    onErrorContainer: onErrorContainer,
    surface: surface,
    onSurface: onSurface,
    surfaceContainerLowest: n1(light ? 100 : 4),
    surfaceContainerLow: n1(light ? 96 : 10),
    surfaceContainer: n1(light ? 94 : 12),
    surfaceContainerHigh: n1(light ? 92 : 17),
    surfaceContainerHighest: n1(light ? 90 : 22),
    onSurfaceVariant: onSurfaceVariant,
    outline: n2(light ? 50 : 60),
    outlineVariant: n2(light ? 80 : 30),
    shadow: Colors.black,
    scrim: Colors.black,
    inverseSurface: inverseSurface,
    onInverseSurface: inverseOnSurface,
    inversePrimary: inversePrimary,
    surfaceTint: surfaceTint,
  );
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> with WidgetsBindingObserver {
  Map<String, dynamic>? _state;
  bool _loading = true;
  String? _error;
  Timer? _ticker;
  int _remaining = 0;
  bool? _receiverOverride;
  int _receiverRequestSeq = 0;
  bool _startupPermissionCheckDone = false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _channel.setMethodCallHandler((call) async {
      if (call.method == 'stateChanged') {
        await _refresh();
      }
      return null;
    });
    _refresh();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _channel.setMethodCallHandler(null);
    _ticker?.cancel();
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) {
      _refresh();
    }
  }

  Future<void> _refresh() async {
    try {
      final result = await _channel.invokeMapMethod<String, dynamic>(
        'getState',
      );
      if (!mounted) return;
      setState(() {
        _state = Map<String, dynamic>.from(result ?? const {});
        _loading = false;
        _error = null;
        _remaining = _intOf('visibilityRemainingSeconds');
      });
      _syncTicker();
      _checkStartupPermissions();
    } on PlatformException catch (e) {
      if (!mounted) return;
      setState(() {
        _loading = false;
        _error = e.message ?? '无法读取互传状态';
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _loading = false;
        _error = '无法读取互传状态';
      });
    }
  }

  void _applyState(dynamic result) {
    if (result is! Map) return;
    if (!mounted) return;
    setState(() {
      _state = Map<String, dynamic>.from(result);
      _receiverOverride = null;
      _loading = false;
      _error = null;
      _remaining = _intOf('visibilityRemainingSeconds');
    });
    _syncTicker();
  }

  void _checkStartupPermissions() {
    if (_startupPermissionCheckDone) return;
    _startupPermissionCheckDone = true;
    if (_intOf('missingPermissions') <= 0) return;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) _invokeAction('requestPermissions');
    });
  }

  void _syncTicker() {
    _ticker?.cancel();
    final active =
        _state?['receiverEnabled'] == true &&
        _state?['visibilityMode'] == 'timed' &&
        _remaining > 0;
    if (!active) return;
    _ticker = Timer.periodic(const Duration(seconds: 1), (timer) async {
      if (!mounted) {
        timer.cancel();
        return;
      }
      if (_remaining <= 1) {
        timer.cancel();
        await _refresh();
      } else {
        setState(() => _remaining -= 1);
      }
    });
  }

  bool _boolOf(String key) => _state?[key] == true;

  bool get _receiverEnabled => _receiverOverride ?? _boolOf('receiverEnabled');

  int _intOf(String key) {
    final value = _state?[key];
    return value is num ? value.toInt() : 0;
  }

  String _stringOf(String key, [String fallback = '']) {
    final value = _state?[key];
    return value is String ? value : fallback;
  }

  void _toast(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(
        SnackBar(content: Text(message), behavior: SnackBarBehavior.floating),
      );
  }

  Future<void> _invokeState(String method, [dynamic arguments]) async {
    try {
      final result = await _channel.invokeMethod(method, arguments);
      _applyState(result);
    } on PlatformException catch (e) {
      _toast(e.message ?? '操作失败，请重试');
    } catch (_) {
      _toast('操作失败，请重试');
    }
  }

  Future<void> _invokeAction(String method, [dynamic arguments]) async {
    try {
      final result = await _channel.invokeMethod(method, arguments);
      if (result is Map) {
        _applyState(result);
      } else if (method == 'requestPermissions') {
        await _refresh();
      }
    } on PlatformException catch (e) {
      _toast(e.message ?? '操作失败，请重试');
    } catch (_) {
      _toast('操作失败，请重试');
    }
  }

  Future<void> _onReceiverEnabledChanged(bool value) async {
    final oldValue = _receiverEnabled;
    if (value && _intOf('missingPermissions') > 0) {
      await _invokeAction('requestPermissions');
      if (!mounted || _intOf('missingPermissions') > 0) return;
    }
    // 先在本帧把本地开关与顶部卡片切到目标态；原生状态切换放到下一帧再
    // 下发，避免主线程被服务停止、共享偏好写入短暂阻塞，导致关闭动画起手一顿。
    setState(() => _receiverOverride = value);
    final seq = ++_receiverRequestSeq;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted || seq != _receiverRequestSeq) return;
      _applyReceiverEnabled(value, oldValue, seq);
    });
  }

  Future<void> _applyReceiverEnabled(
    bool value,
    bool oldValue,
    int seq,
  ) async {
    try {
      final result = await _channel.invokeMapMethod<String, dynamic>(
        'setReceiverEnabled',
        value,
      );
      if (!mounted || seq != _receiverRequestSeq) return;
      setState(() {
        _state = Map<String, dynamic>.from(result ?? const {});
        _receiverOverride = null;
        _remaining = _intOf('visibilityRemainingSeconds');
      });
      _syncTicker();
    } on PlatformException catch (e) {
      if (!mounted || seq != _receiverRequestSeq) return;
      setState(() => _receiverOverride = oldValue);
      _toast(e.message ?? '操作失败，请重试');
    } catch (_) {
      if (!mounted || seq != _receiverRequestSeq) return;
      setState(() => _receiverOverride = oldValue);
      _toast('操作失败，请重试');
    }
  }

  void _onVisibilityChanged(Set<String> selection) {
    if (selection.isEmpty) return;
    final mode = selection.first;
    if (mode == _stringOf('visibilityMode')) return;
    _invokeState('setVisibilityMode', mode);
  }

  @override
  Widget build(BuildContext context) {
    final brightness = Theme.of(context).brightness;
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle(
        statusBarColor: Colors.transparent,
        systemNavigationBarColor: Colors.transparent,
        statusBarIconBrightness: brightness == Brightness.dark
            ? Brightness.light
            : Brightness.dark,
        statusBarBrightness: brightness,
        systemNavigationBarIconBrightness: brightness == Brightness.dark
            ? Brightness.light
            : Brightness.dark,
        systemNavigationBarDividerColor: Colors.transparent,
      ),
      child: Scaffold(
        body: SafeArea(
          child: _loading
              ? const Center(child: CircularProgressIndicator())
              : _error != null
              ? _ErrorView(message: _error!, onRetry: _refresh)
              : LayoutBuilder(
                  builder: (context, constraints) {
                    final horizontal =
                        constraints.maxWidth >
                            HuchuanTokens.contentMaxWidth +
                                HuchuanTokens.pageHorizontal * 2
                        ? (constraints.maxWidth -
                                  HuchuanTokens.contentMaxWidth) /
                              2
                        : HuchuanTokens.pageHorizontal;
                    return RefreshIndicator(
                      onRefresh: _refresh,
                      edgeOffset: 12,
                      child: ListView(
                        padding: EdgeInsets.fromLTRB(
                          horizontal,
                          HuchuanTokens.pageTop,
                          horizontal,
                          HuchuanTokens.pageBottom,
                        ),
                        physics: const AlwaysScrollableScrollPhysics(),
                        children: [
                          const _TopBar(),
                          const SizedBox(height: HuchuanTokens.cardGap),
                          _HeroCard(
                            state: _state ?? const {},
                            enabled: _receiverEnabled,
                            remainingSeconds: _remaining,
                          ),
                          const SizedBox(height: HuchuanTokens.cardGap),
                          _ActionRow(
                            onPickFiles: () => _invokeAction('pickFiles'),
                            onPickFolder: () => _invokeAction('pickFolder'),
                          ),
                          if (_boolOf('mandatoryPermissionsMissing') ||
                              _boolOf('nearbyPermissionsMissing') ||
                              _intOf('missingPermissions') > 0) ...[
                            const SizedBox(height: HuchuanTokens.cardGap),
                            _PermissionBanner(
                              message:
                                  _boolOf('mandatoryPermissionsMissing') ||
                                      _boolOf('nearbyPermissionsMissing')
                                  ? '缺少附近设备权限'
                                  : '通知权限未开启',
                              onTap: () => _invokeAction('requestPermissions'),
                            ),
                          ],
                          if (_state?['bluetoothEnabled'] == false) ...[
                            const SizedBox(height: HuchuanTokens.cardGap),
                            _PermissionBanner(
                              icon: Icons.bluetooth_disabled_rounded,
                              message: '蓝牙已关闭，无法发现附近设备',
                              actionLabel: '去开启',
                              onTap: () =>
                                  _invokeAction('openBluetoothSettings'),
                            ),
                          ],
                          if (_state?['wifiEnabled'] == false) ...[
                            const SizedBox(height: HuchuanTokens.cardGap),
                            _PermissionBanner(
                              icon: Icons.wifi_off_rounded,
                              message: 'Wi‑Fi 已关闭，传输可能不可用',
                              actionLabel: '去开启',
                              onTap: () => _invokeAction('openWifiSettings'),
                            ),
                          ],
                          const SizedBox(height: HuchuanTokens.sectionGap),
                          const _SectionLabel('接收'),
                          const SizedBox(height: 8),
                          _ReceiveCard(
                            enabled: _receiverEnabled,
                            mode: _stringOf('visibilityMode', 'always'),
                            onEnabledChanged: _onReceiverEnabledChanged,
                            onVisibilityChanged: _onVisibilityChanged,
                          ),
                          const SizedBox(height: HuchuanTokens.sectionGap),
                          const _SectionLabel('更多设置'),
                          const SizedBox(height: 8),
                          _SettingsCard(
                            keepScreenOn: _boolOf('keepScreenOn'),
                            transferDetails: _boolOf('transferDetails'),
                            onKeepScreenOn: (value) =>
                                _invokeState('setKeepScreenOn', value),
                            onTransferDetails: (value) =>
                                _invokeState('setTransferDetails', value),
                          ),
                        ],
                      ),
                    );
                  },
                ),
        ),
      ),
    );
  }
}

class _TopBar extends StatelessWidget {
  const _TopBar();

  @override
  Widget build(BuildContext context) {
    return Row(
      key: const Key('huchuan-top-bar'),
      children: [
        Expanded(
          child: Text(
            '互传',
            style: Theme.of(context).textTheme.headlineSmall
                ?.copyWith(fontWeight: FontWeight.w800, letterSpacing: 1),
          ),
        ),
      ],
    );
  }
}

class _HeroCard extends StatelessWidget {
  const _HeroCard({
    required this.state,
    required this.enabled,
    required this.remainingSeconds,
  });

  final Map<String, dynamic> state;
  final bool enabled;
  final int remainingSeconds;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final deviceName = state['deviceName'] is String
        ? state['deviceName'] as String
        : '我的设备';
    final mode = state['visibilityMode'] == 'timed' ? 'timed' : 'always';
    final countdown = _formatDuration(remainingSeconds);
    final statusText = !enabled
        ? '接收已关闭'
        : (mode == 'timed' ? '接收中 · 剩余 $countdown' : '接收中 · 附近可见');
    final baseTheme = Theme.of(context);
    final lightTheme = scheme.brightness == Brightness.light;
    final heroBackground = lightTheme
        ? scheme.inverseSurface
        : scheme.surfaceContainerHigh;
    final heroForeground = lightTheme
        ? scheme.onInverseSurface
        : scheme.onSurface;
    final heroMuted = lightTheme
        ? scheme.onInverseSurface.withValues(alpha: 0.72)
        : scheme.onSurfaceVariant;
    final heroAccent = lightTheme ? scheme.inversePrimary : scheme.primary;
    return Theme(
      data: baseTheme.copyWith(
        cardTheme: baseTheme.cardTheme.copyWith(
          color: heroBackground,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(HuchuanTokens.radiusMainCard),
            side: BorderSide.none,
          ),
        ),
      ),
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Container(
                          width: 8,
                          height: 8,
                          decoration: BoxDecoration(
                            color: enabled ? heroAccent : heroMuted,
                            shape: BoxShape.circle,
                          ),
                        ),
                        const SizedBox(width: 6),
                        Expanded(
                          child: Text(
                            statusText,
                            style: Theme.of(context).textTheme.labelMedium
                                ?.copyWith(
                                  color: enabled
                                      ? heroAccent
                                      : heroMuted,
                                  fontWeight: FontWeight.w600,
                                ),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 12),
                    Text(
                      deviceName,
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      style: Theme.of(context).textTheme.titleLarge
                          ?.copyWith(
                            color: heroForeground,
                            fontWeight: FontWeight.w800,
                            height: 1.15,
                          ),
                    ),
                    const SizedBox(height: 14),
                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: [
                        _ProtocolChip(
                          label: '互传联盟',
                          background: heroForeground.withValues(alpha: 0.12),
                          foreground: heroForeground,
                        ),
                        _ProtocolChip(
                          label: '谷歌互传',
                          background: heroForeground.withValues(alpha: 0.12),
                          foreground: heroForeground,
                        ),
                      ],
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 12),
              Container(
                width: 44,
                height: 44,
                decoration: BoxDecoration(
                  color: enabled
                      ? (lightTheme ? heroAccent : scheme.primaryContainer)
                      : heroForeground.withValues(alpha: 0.12),
                  borderRadius: BorderRadius.circular(
                    HuchuanTokens.radiusIconContainer,
                  ),
                  border: Border.all(color: Colors.transparent),
                ),
                child: Icon(
                  enabled
                      ? Icons.wifi_tethering_rounded
                      : Icons.wifi_tethering_off_rounded,
                  size: 24,
                  color: enabled
                      ? (lightTheme ? heroBackground : scheme.onPrimaryContainer)
                      : heroForeground,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _ProtocolChip extends StatelessWidget {
  const _ProtocolChip({
    required this.label,
    required this.background,
    required this.foreground,
  });

  final String label;
  final Color background;
  final Color foreground;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
      decoration: BoxDecoration(
        color: background,
        borderRadius: BorderRadius.circular(HuchuanTokens.radiusIconContainer),
      ),
      child: Text(label, style: TextStyle(color: foreground, fontSize: 14)),
    );
  }
}

class _ActionRow extends StatelessWidget {
  const _ActionRow({required this.onPickFiles, required this.onPickFolder});

  final VoidCallback onPickFiles;
  final VoidCallback onPickFolder;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Expanded(
          child: _ActionCard(
            icon: Icons.send_rounded,
            title: '发送文件',
            primary: true,
            onTap: onPickFiles,
          ),
        ),
        const SizedBox(width: HuchuanTokens.cardGap),
        Expanded(
          child: _ActionCard(
            icon: Icons.folder_rounded,
            title: '发送文件夹',
            primary: false,
            onTap: onPickFolder,
          ),
        ),
      ],
    );
  }
}

class _ActionCard extends StatelessWidget {
  const _ActionCard({
    required this.icon,
    required this.title,
    required this.primary,
    required this.onTap,
  });

  final IconData icon;
  final String title;
  final bool primary;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final bg = primary ? scheme.primary : scheme.surfaceContainerLow;
    final fg = primary ? scheme.onPrimary : scheme.onSurface;
    final iconBg = primary
        ? scheme.onPrimary.withValues(alpha: 0.16)
        : scheme.secondaryContainer;
    final iconFg = primary ? scheme.onPrimary : scheme.onSecondaryContainer;
    final buttonStyle = ButtonStyle(
      minimumSize: const WidgetStatePropertyAll(Size(0, 112)),
      padding: const WidgetStatePropertyAll(EdgeInsets.all(16)),
      alignment: Alignment.centerLeft,
      backgroundColor: WidgetStatePropertyAll(bg),
      foregroundColor: WidgetStatePropertyAll(fg),
      overlayColor: WidgetStatePropertyAll(
        (primary ? scheme.onPrimary : scheme.primary).withValues(alpha: 0.10),
      ),
      elevation: const WidgetStatePropertyAll(0),
      shadowColor: const WidgetStatePropertyAll(Colors.transparent),
      surfaceTintColor: const WidgetStatePropertyAll(Colors.transparent),
      tapTargetSize: MaterialTapTargetSize.padded,
      shape: WidgetStatePropertyAll(
        RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(HuchuanTokens.radiusCard),
          side: primary
              ? BorderSide.none
              : BorderSide(
                  color: scheme.outlineVariant.withValues(alpha: 0.55),
                  width: 0.8,
                ),
        ),
      ),
    );
    final content = Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          width: 44,
          height: 44,
          decoration: BoxDecoration(
            color: iconBg,
            borderRadius: BorderRadius.circular(
              HuchuanTokens.radiusIconContainer,
            ),
          ),
          child: Icon(icon, color: iconFg, size: 24),
        ),
        const SizedBox(height: 16),
        Text(
          title,
          style: Theme.of(context).textTheme.titleMedium
              ?.copyWith(color: fg, fontWeight: FontWeight.w700),
        ),
      ],
    );
    return primary
        ? FilledButton(onPressed: onTap, style: buttonStyle, child: content)
        : FilledButton.tonal(
            onPressed: onTap,
            style: buttonStyle,
            child: content,
          );
  }
}

class _PermissionBanner extends StatelessWidget {
  const _PermissionBanner({
    required this.onTap,
    this.icon = Icons.warning_amber_rounded,
    this.message = '缺少附近设备权限',
    this.actionLabel = '去授权',
  });

  final VoidCallback onTap;
  final IconData icon;
  final String message;
  final String actionLabel;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return ClipRRect(
      // MaterialBanner 官方组件没有 shape 参数，这里只按现有卡片圆角裁切，
      // 背景、文字、内边距仍全部来自 MaterialBannerTheme。
      borderRadius: BorderRadius.circular(HuchuanTokens.radiusCard),
      child: MaterialBanner(
        leading: Icon(icon, color: scheme.onErrorContainer, size: 24),
        content: Text(message),
        actions: [
          FilledButton.tonal(
            onPressed: onTap,
            style: FilledButton.styleFrom(
              minimumSize: const Size(0, HuchuanTokens.minTouchTarget),
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
              tapTargetSize: MaterialTapTargetSize.padded,
            ),
            child: Text(actionLabel),
          ),
        ],
      ),
    );
  }
}

class _SectionLabel extends StatelessWidget {
  const _SectionLabel(this.label);

  final String label;

  @override
  Widget build(BuildContext context) {
    return Text(
      label,
      style: Theme.of(context).textTheme.labelLarge?.copyWith(
        color: Theme.of(context).colorScheme.onSurfaceVariant,
        fontWeight: FontWeight.w700,
      ),
    );
  }
}

class _ReceiveCard extends StatelessWidget {
  const _ReceiveCard({
    required this.enabled,
    required this.mode,
    required this.onEnabledChanged,
    required this.onVisibilityChanged,
  });

  final bool enabled;
  final String mode;
  final ValueChanged<bool> onEnabledChanged;
  final ValueChanged<Set<String>> onVisibilityChanged;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  width: 44,
                  height: 44,
                  decoration: BoxDecoration(
                    color: enabled
                        ? scheme.primaryContainer
                        : scheme.surfaceContainerHighest,
                    borderRadius: BorderRadius.circular(
                      HuchuanTokens.radiusIconContainer,
                    ),
                  ),
                  child: Icon(
                    enabled ? Icons.sensors_rounded : Icons.sensors_off_rounded,
                    size: 24,
                    color: enabled
                        ? scheme.onPrimaryContainer
                        : scheme.onSurfaceVariant,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    '接收文件',
                    style: Theme.of(context).textTheme.titleMedium
                        ?.copyWith(fontWeight: FontWeight.w700),
                  ),
                ),
                Switch(value: enabled, onChanged: onEnabledChanged),
              ],
            ),
            SizedBox(
              width: double.infinity,
              child: AnimatedSize(
                duration: const Duration(milliseconds: 220),
                curve: Curves.easeOutCubic,
                alignment: Alignment.topCenter,
                child: enabled
                    ? SizedBox(
                        width: double.infinity,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Padding(
                              padding: const EdgeInsets.symmetric(vertical: 12),
                              child: Divider(
                                height: 1,
                                color: scheme.outlineVariant.withValues(alpha: 0.6),
                              ),
                            ),
                            SizedBox(
                              width: double.infinity,
                              child: _VisibilityTabs(
                                mode: mode,
                                onChanged: onVisibilityChanged,
                              ),
                            ),
                          ],
                        ),
                      )
                    : const SizedBox.shrink(),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// 接收可见范围切换：官方非滚动等宽 [TabBar] + 自定义圆角指示块。
///
/// Flutter 的 SegmentedButton 会把中间选中段强制改成无圆角方块，这里改用
/// TabBar 承载等宽分段、选中态、按压反馈与无障碍语义；指示块走官方
/// BoxDecoration indicator，并显式关闭 2dp 默认下划线留白。
class _VisibilityTabs extends StatefulWidget {
  const _VisibilityTabs({required this.mode, required this.onChanged});

  final String mode;
  final ValueChanged<Set<String>> onChanged;

  @override
  State<_VisibilityTabs> createState() => _VisibilityTabsState();
}

class _VisibilityTabsState extends State<_VisibilityTabs>
    with SingleTickerProviderStateMixin {
  late final TabController _controller = TabController(
    length: 2,
    vsync: this,
    initialIndex: _index,
  );

  int get _index => widget.mode == 'timed' ? 1 : 0;

  @override
  void didUpdateWidget(covariant _VisibilityTabs oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (_controller.index != _index) {
      _controller.animateTo(_index);
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final radius = BorderRadius.circular(999);
    final textTheme = Theme.of(context).textTheme;
    const items = [
      (icon: Icons.public_rounded, label: '始终可见', value: 'always'),
      (icon: Icons.timer_rounded, label: '10 分钟', value: 'timed'),
    ];
    return Container(
      padding: const EdgeInsets.all(4),
      decoration: BoxDecoration(
        color: scheme.surfaceContainerHighest,
        borderRadius: radius,
      ),
      child: SizedBox(
        height: 40,
        child: TabBar(
          controller: _controller,
          isScrollable: false,
          indicator: BoxDecoration(
            color: scheme.primaryContainer,
            borderRadius: radius,
          ),
          indicatorSize: TabBarIndicatorSize.tab,
          indicatorWeight: 0,
          indicatorPadding: EdgeInsets.zero,
          dividerColor: Colors.transparent,
          dividerHeight: 0,
          labelPadding: EdgeInsets.zero,
          splashFactory: NoSplash.splashFactory,
          splashBorderRadius: radius,
          overlayColor: const WidgetStatePropertyAll(Colors.transparent),
          labelColor: scheme.onPrimaryContainer,
          unselectedLabelColor: scheme.onSurfaceVariant,
          labelStyle: textTheme.labelLarge?.copyWith(
            fontSize: 14,
            fontWeight: FontWeight.w700,
          ),
          unselectedLabelStyle: textTheme.labelLarge?.copyWith(
            fontSize: 14,
            fontWeight: FontWeight.w500,
          ),
          onTap: (i) {
            final next = items[i].value;
            if (next == items[_index].value) return;
            widget.onChanged({next});
          },
          tabs: [
            for (final item in items)
              Tab(
                key: ValueKey('visibility-tab-${item.value}'),
                height: 40,
                child: FittedBox(
                  fit: BoxFit.scaleDown,
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(item.icon, size: 20),
                      const SizedBox(width: 8),
                      Text(item.label, maxLines: 1),
                    ],
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}

class _SettingsCard extends StatelessWidget {
  const _SettingsCard({
    required this.keepScreenOn,
    required this.transferDetails,
    required this.onKeepScreenOn,
    required this.onTransferDetails,
  });

  final bool keepScreenOn;
  final bool transferDetails;
  final ValueChanged<bool> onKeepScreenOn;
  final ValueChanged<bool> onTransferDetails;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Card(
      child: Column(
        children: [
          _SettingsTile(
            icon: Icons.light_mode_rounded,
            title: '传输时保持屏幕常亮',
            value: keepScreenOn,
            onChanged: onKeepScreenOn,
          ),
          _tileDivider(scheme),
          _SettingsTile(
            icon: Icons.analytics_rounded,
            title: '显示传输详情',
            value: transferDetails,
            onChanged: onTransferDetails,
          ),
        ],
      ),
    );
  }

  Widget _tileDivider(ColorScheme scheme) => Divider(
    height: 1,
    thickness: 1,
    indent: 68,
    color: scheme.outlineVariant.withValues(alpha: 0.45),
  );
}

class _SettingsTile extends StatelessWidget {
  const _SettingsTile({
    required this.icon,
    required this.title,
    required this.value,
    required this.onChanged,
  });

  final IconData icon;
  final String title;
  final bool value;
  final ValueChanged<bool> onChanged;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return SwitchListTile(
      value: value,
      onChanged: onChanged,
      title: Text(title),
      secondary: Container(
        width: 40,
        height: 40,
        decoration: BoxDecoration(
          color: scheme.primary.withValues(alpha: 0.12),
          borderRadius: BorderRadius.circular(HuchuanTokens.radiusSettingsIcon),
        ),
        child: Icon(icon, size: 20, color: scheme.primary),
      ),
    );
  }
}

class _ErrorView extends StatelessWidget {
  const _ErrorView({required this.message, required this.onRetry});

  final String message;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              Icons.error_outline_rounded,
              size: 48,
              color: Theme.of(context).colorScheme.error,
            ),
            const SizedBox(height: 12),
            Text(message, textAlign: TextAlign.center),
            const SizedBox(height: 16),
            FilledButton.icon(
              onPressed: onRetry,
              icon: const Icon(Icons.refresh_rounded),
              label: const Text('重试'),
            ),
          ],
        ),
      ),
    );
  }
}

String _formatDuration(int seconds) {
  final safe = seconds < 0 ? 0 : seconds;
  final minutes = (safe ~/ 60).toString().padLeft(2, '0');
  final secs = (safe % 60).toString().padLeft(2, '0');
  return '$minutes:$secs';
}
