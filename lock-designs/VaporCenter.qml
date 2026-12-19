// Dystopian Vaporware 2177 — Centered Chromatic Architectural Lockscreen
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Features a centered Fluorescent White (#f0f4fa) clock with subtle Electric Aqua
// (#2ed8d8) / Hot Vapor Magenta (#d948b8) chromatic glow and a thin industrial
// architectural frame on Wet Asphalt (#0e1015).
// Edit here or with:
//   omarchy-shell lock editDesign my-vaporcenter
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 2

  // Dystopian Vaporware 2177 — Wet Asphalt & High-Voltage Neon Palette
  readonly property color wetAsphalt: "#0e1015"
  readonly property color deepAlley: "#090a0e"
  readonly property color neonHaze: "#2e1d36"
  readonly property color weatheredConcrete: "#232732"
  readonly property color cardSurface: Qt.rgba(14 / 255, 16 / 255, 21 / 255, 0.90)
  readonly property color inputFill: Qt.rgba(9 / 255, 10 / 255, 14 / 255, 0.95)
  readonly property color softShadow: Qt.rgba(4 / 255, 5 / 255, 8 / 255, 0.78)
  readonly property color rainMist: "#ced4e0"
  readonly property color fluorWhite: "#f0f4fa"
  readonly property color dampSlate: "#687082"
  readonly property color electricCyan: "#2ed8d8"
  readonly property color brightCyan: "#5ef2f2"
  readonly property color vaporMagenta: "#d948b8"
  readonly property color brightMagenta: "#f56cd8"
  readonly property color acidGreen: "#5cd645"
  readonly property color sodiumYellow: "#f2cf3d"
  readonly property color roseCrimson: "#e8486e"
  readonly property color brightCrimson: "#ff6e91"

  readonly property string displayFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["Space Grotesk", "Inter", "Adwaita Sans", "DejaVu Sans"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "sans-serif"
  }

  readonly property string monoFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["JetBrainsMono Nerd Font", "Adwaita Mono", "Liberation Mono", "DejaVu Sans Mono"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "monospace"
  }

  property bool useImperial: true

  function parseWeatherUnit(jsonText) {
    try {
      var cfg = JSON.parse(jsonText)
      if (cfg && Array.isArray(cfg.plugins)) {
        for (var i = 0; i < cfg.plugins.length; i++) {
          var p = cfg.plugins[i]
          if (p && p.id === "io.github.sirjul1337.lock-explorer" && typeof p.weatherUnit === "string") {
            var pu = p.weatherUnit.toLowerCase()
            if (pu === "metric" || pu === "c") return false
            if (pu === "imperial" || pu === "f") return true
          }
        }
      }
      var layout = cfg && cfg.bar && cfg.bar.layout
      if (layout && typeof layout === "object") {
        var zones = Object.keys(layout)
        for (var z = 0; z < zones.length; z++) {
          var list = layout[zones[z]]
          if (!Array.isArray(list)) continue
          for (var j = 0; j < list.length; j++) {
            var entry = list[j]
            if (entry && entry.id === "omarchy.weather" && typeof entry.unit === "string") {
              var u = entry.unit.toLowerCase()
              if (u === "metric") return false
              if (u === "imperial") return true
            }
          }
        }
      }
    } catch (e) {}
    return true
  }

  CappedFile {
    path: Quickshell.env("HOME") + "/.config/omarchy/shell.json"
    maxBytes: 65536
    onLoaded: lock.useImperial = lock.parseWeatherUnit(text())
  }

  LiveWeather {
    id: weather
    lock: lock
  }

  readonly property string weatherTemp: weather.current
    ? (lock.useImperial ? weather.current.temp_F + "°F" : weather.current.temp_C + "°C")
    : ""
  readonly property string weatherDisplay: weatherTemp.length > 0
    ? (weather.condition.length > 0 ? weatherTemp + "  •  " + weather.condition.toUpperCase() : weatherTemp)
    : ""

  readonly property bool activeInput: lock.authenticatingPassword || lock.passwordText.length > 0

  // 1. Active Dystopian Vaporware 2177 wallpaper with dark wet-asphalt vignette
  Wallpaper {
    anchors.fill: parent
    lock: lock
    blur: 0.05
    dim: 0.18
    contrast: 0.04
    vignette: true
    vignetteTop: 0.28
    vignetteMiddle: 0.05
    vignetteBottom: 0.36
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Centered Architectural Clock Frame on Wet Asphalt (#0e1015)
  Rectangle {
    id: centerPlaque
    visible: !lock.hideTime
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.bottom: authStack.top
    anchors.bottomMargin: Math.round(Math.max(36, Math.min(72, lock.height * 0.056)))
    width: Math.max(clockCol.implicitWidth + 176, 624)
    height: clockCol.implicitHeight + 98
    radius: 2
    color: lock.cardSurface
    border.width: 1
    border.color: lock.weatheredConcrete
    clip: true

    layer.enabled: true
    layer.effect: MultiEffect {
      shadowEnabled: true
      shadowColor: lock.softShadow
      shadowBlur: 0.84
      shadowVerticalOffset: 12
    }

    // Thin inner architectural hairline frame
    Rectangle {
      anchors.fill: parent
      anchors.margins: 8
      radius: 1
      color: "transparent"
      border.width: 1
      border.color: lock.withAlpha(lock.dampSlate, 0.42)
    }

    // Precision corner registration ticks & faint architectural horizon ring
    Canvas {
      id: archBackdrop
      anchors.fill: parent
      onPaint: {
        var ctx = getContext("2d")
        ctx.clearRect(0, 0, width, height)
        var cx = width / 2
        var cy = height / 2

        // Faint cyber-horizon reticle behind the clock
        ctx.save()
        ctx.strokeStyle = "rgba(46,216,216,0.14)"
        ctx.lineWidth = 1.2
        ctx.beginPath()
        ctx.arc(cx, cy, Math.min(width, height) * 0.42, 0, Math.PI * 2)
        ctx.stroke()

        ctx.strokeStyle = "rgba(217,72,184,0.16)"
        ctx.setLineDash([5, 7])
        ctx.beginPath()
        ctx.arc(cx, cy, Math.min(width, height) * 0.35, 0, Math.PI * 2)
        ctx.stroke()
        ctx.setLineDash([])

        // Subtle cyan (left) & magenta (right) outer chromatic telemetry arcs
        ctx.strokeStyle = "rgba(46,216,216,0.36)"
        ctx.lineWidth = 1.8
        ctx.beginPath()
        ctx.arc(cx, cy, Math.min(width, height) * 0.46, Math.PI * 0.72, Math.PI * 1.28)
        ctx.stroke()

        ctx.strokeStyle = "rgba(217,72,184,0.36)"
        ctx.beginPath()
        ctx.arc(cx, cy, Math.min(width, height) * 0.46, -Math.PI * 0.28, Math.PI * 0.28)
        ctx.stroke()
        ctx.restore()

        // Industrial corner registration ticks
        var pad = 14
        var arm = 28
        ctx.lineWidth = 2.0
        ctx.lineCap = "square"

        // Top-left & Top-right: Electric Aqua (#2ed8d8)
        ctx.strokeStyle = "#2ed8d8"
        ctx.beginPath()
        ctx.moveTo(pad, pad + arm); ctx.lineTo(pad, pad); ctx.lineTo(pad + arm, pad)
        ctx.moveTo(width - pad - arm, pad); ctx.lineTo(width - pad, pad); ctx.lineTo(width - pad, pad + arm)
        ctx.stroke()

        // Bottom-left: Hot Vapor Magenta (#d948b8) | Bottom-right: Acid Matrix Green (#5cd645)
        ctx.strokeStyle = "#d948b8"
        ctx.beginPath()
        ctx.moveTo(pad, height - pad - arm); ctx.lineTo(pad, height - pad); ctx.lineTo(pad + arm, height - pad)
        ctx.stroke()

        ctx.strokeStyle = "#5cd645"
        ctx.beginPath()
        ctx.moveTo(width - pad - arm, height - pad); ctx.lineTo(width - pad, height - pad); ctx.lineTo(width - pad, height - pad - arm)
        ctx.stroke()

        // Micro neon registration squares
        var pips = [
          [pad + 6, pad + 6, "#2ed8d8"],
          [width - pad - 10, pad + 6, "#2ed8d8"],
          [pad + 6, height - pad - 10, "#d948b8"],
          [width - pad - 10, height - pad - 10, "#5cd645"]
        ]
        for (var i = 0; i < pips.length; i++) {
          ctx.fillStyle = pips[i][2]
          ctx.fillRect(pips[i][0], pips[i][1], 4, 4)
        }
      }
      onWidthChanged: requestPaint()
      onHeightChanged: requestPaint()
    }

    Column {
      id: clockCol
      anchors.centerIn: parent
      spacing: 10

      // Industrial sector eyebrow
      Row {
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 12

        Rectangle {
          width: 32; height: 1
          anchors.verticalCenter: parent.verticalCenter
          color: lock.withAlpha(lock.electricCyan, 0.85)
        }

        Text {
          text: "DYSTOPIAN VAPORWARE  //  2177"
          textFormat: Text.PlainText
          color: lock.electricCyan
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.80)
          font.weight: Font.Bold
          font.letterSpacing: 3.2
        }

        Rectangle {
          width: 32; height: 1
          anchors.verticalCenter: parent.verticalCenter
          color: lock.withAlpha(lock.vaporMagenta, 0.85)
        }
      }

      // Centered Fluorescent White (#f0f4fa) Clock with subtle Cyan/Magenta chromatic glow
      Item {
        anchors.horizontalCenter: parent.horizontalCenter
        width: mainClockRow.implicitWidth + 12
        height: mainClockRow.implicitHeight

        // Subtle left Electric Aqua chromatic offset
        Row {
          anchors.centerIn: parent
          anchors.horizontalCenterOffset: -2.4
          anchors.verticalCenterOffset: -0.6
          spacing: 8
          opacity: 0.34

          Text {
            text: lock.clock("HH")
            textFormat: Text.PlainText
            color: lock.electricCyan
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 8.0)
            font.weight: Font.Bold
            font.letterSpacing: 6
          }
          Text {
            text: ":"
            textFormat: Text.PlainText
            color: lock.electricCyan
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 7.0)
            font.weight: Font.Bold
            anchors.verticalCenter: parent.verticalCenter
            anchors.verticalCenterOffset: -6
          }
          Text {
            text: lock.clock("mm")
            textFormat: Text.PlainText
            color: lock.electricCyan
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 8.0)
            font.weight: Font.Bold
            font.letterSpacing: 6
          }
        }

        // Subtle right Hot Vapor Magenta chromatic offset
        Row {
          anchors.centerIn: parent
          anchors.horizontalCenterOffset: 2.4
          anchors.verticalCenterOffset: 0.6
          spacing: 8
          opacity: 0.34

          Text {
            text: lock.clock("HH")
            textFormat: Text.PlainText
            color: lock.vaporMagenta
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 8.0)
            font.weight: Font.Bold
            font.letterSpacing: 6
          }
          Text {
            text: ":"
            textFormat: Text.PlainText
            color: lock.vaporMagenta
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 7.0)
            font.weight: Font.Bold
            anchors.verticalCenter: parent.verticalCenter
            anchors.verticalCenterOffset: -6
          }
          Text {
            text: lock.clock("mm")
            textFormat: Text.PlainText
            color: lock.vaporMagenta
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 8.0)
            font.weight: Font.Bold
            font.letterSpacing: 6
          }
        }

        // Primary crisp Fluorescent White (#f0f4fa) clock digits
        Row {
          id: mainClockRow
          anchors.centerIn: parent
          spacing: 8

          Text {
            text: lock.clock("HH")
            textFormat: Text.PlainText
            color: lock.fluorWhite
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 8.0)
            font.weight: Font.Bold
            font.letterSpacing: 6
          }

          Text {
            text: ":"
            textFormat: Text.PlainText
            color: lock.electricCyan
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 7.0)
            font.weight: Font.Bold
            anchors.verticalCenter: parent.verticalCenter
            anchors.verticalCenterOffset: -6
          }

          Text {
            text: lock.clock("mm")
            textFormat: Text.PlainText
            color: lock.fluorWhite
            font.family: lock.displayFont
            font.pixelSize: Math.round(Style.font.baseSize * 8.0)
            font.weight: Font.Bold
            font.letterSpacing: 6
          }
        }
      }

      // Cyber-neon architectural divider with 4 neon status pips
      Canvas {
        anchors.horizontalCenter: parent.horizontalCenter
        width: 400
        height: 22
        onPaint: {
          var ctx = getContext("2d")
          ctx.clearRect(0, 0, width, height)
          var cy = height / 2
          var cx = width / 2

          var grad = ctx.createLinearGradient(8, 0, width - 8, 0)
          grad.addColorStop(0.0, "rgba(46,216,216,0.0)")
          grad.addColorStop(0.25, "rgba(46,216,216,0.88)")
          grad.addColorStop(0.50, "rgba(217,72,184,0.92)")
          grad.addColorStop(0.75, "rgba(92,214,69,0.88)")
          grad.addColorStop(1.0, "rgba(92,214,69,0.0)")
          ctx.fillStyle = grad
          ctx.fillRect(8, cy - 1, width - 16, 1.8)

          // Central status pip housing
          ctx.fillStyle = "#090a0e"
          ctx.fillRect(cx - 28, cy - 6, 56, 12)
          ctx.strokeStyle = "#232732"
          ctx.lineWidth = 1.2
          ctx.strokeRect(cx - 28, cy - 6, 56, 12)

          var cols = ["#2ed8d8", "#d948b8", "#5cd645", "#f2cf3d"]
          for (var i = 0; i < 4; i++) {
            ctx.fillStyle = cols[i]
            ctx.fillRect(cx - 20 + i * 12, cy - 2.5, 5, 5)
          }
        }
      }

      // Date readout
      Text {
        anchors.horizontalCenter: parent.horizontalCenter
        topPadding: 2
        text: (lock.date("dddd") + "  •  " + lock.date("MMMM d, yyyy")).toUpperCase()
        textFormat: Text.PlainText
        color: lock.rainMist
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.94)
        font.weight: Font.Medium
        font.letterSpacing: 2.8
      }

      // Live weather readout
      Text {
        visible: lock.weatherDisplay.length > 0
        anchors.horizontalCenter: parent.horizontalCenter
        topPadding: 2
        text: lock.weatherDisplay
        textFormat: Text.PlainText
        color: lock.brightMagenta
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.86)
        font.weight: Font.Medium
        font.letterSpacing: 2.2
      }
    }
  }

  // 3. Centered Deep Alley Shadow Password Field & Status Banner
  Column {
    id: authStack
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.verticalCenter: parent.verticalCenter
    anchors.verticalCenterOffset: Math.round(lock.height * 0.17)
    spacing: 14

    PasswordField {
      id: field
      lock: lock
      anchors.horizontalCenter: parent.horizontalCenter
      width: 382
      height: 50
      radius: 2
      outlineThickness: 1
      showLockGlyph: false
      shakeOnFail: true
      textAlignment: TextInput.AlignHCenter
      placeholder: lock.tr("ENTER ACCESS KEY")
      color: lock.inputFill
      textColor: lock.fluorWhite
      mutedColor: lock.dampSlate
      accentColor: lock.electricCyan
      errorColor: lock.brightCrimson
      outlineColor: lock.activeInput ? lock.brightCyan : lock.withAlpha(lock.electricCyan, 0.56)
      outlineErrorColor: lock.roseCrimson
    }

    Binding {
      target: field.input
      property: "color"
      value: field.revealed ? lock.fluorWhite : lock.rainMist
    }

    Rectangle {
      anchors.horizontalCenter: parent.horizontalCenter
      opacity: lock.snapshotMode ? 0 : 1
      width: statusText.implicitWidth + 34
      height: 28
      radius: 2
      color: lock.cardSurface
      border.width: 1
      border.color: lock.failedAttempts > 0 ? lock.roseCrimson : lock.withAlpha(lock.vaporMagenta, 0.58)

      Text {
        id: statusText
        anchors.centerIn: parent
        text: lock.failedAttempts > 0
          ? lock.tr(lock.failedAttempts === 1 ? "1 ACCESS DENIED" : "%1 ACCESS DENIED").arg(lock.failedAttempts)
          : (lock.userName.toUpperCase() + "  //  SECTOR 2177  •  PRESS ENTER")
        textFormat: Text.PlainText
        color: lock.failedAttempts > 0 ? lock.brightCrimson : lock.rainMist
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.80)
        font.weight: Font.Medium
        font.letterSpacing: 2.2
      }
    }
  }
}
