// Dystopian Vaporware 2177 — Asymmetric Bottom-Left Industrial HUD Lockscreen
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Anchored bottom-left as a wet-asphalt concrete industrial HUD accented in
// Electric Aqua (#2ed8d8), Hot Vapor Magenta (#d948b8), and Acid Matrix Green
// (#5cd645) status pips on Wet Asphalt (#0e1015).
// Edit here or with:
//   omarchy-shell lock editDesign my-vaporside
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 2

  readonly property int marginX: Math.round(Math.max(48, width * 0.052))
  readonly property int marginY: Math.round(Math.max(44, height * 0.062))
  readonly property int panelWidth: Math.min(480, Math.round(width * 0.35))

  // Dystopian Vaporware 2177 — Wet Asphalt & High-Voltage Neon Palette
  readonly property color wetAsphalt: "#0e1015"
  readonly property color deepAlley: "#090a0e"
  readonly property color neonHaze: "#2e1d36"
  readonly property color weatheredConcrete: "#232732"
  readonly property color hudPanel: Qt.rgba(14 / 255, 16 / 255, 21 / 255, 0.92)
  readonly property color shadowStrip: Qt.rgba(9 / 255, 10 / 255, 14 / 255, 0.96)
  readonly property color softShadow: Qt.rgba(4 / 255, 5 / 255, 8 / 255, 0.76)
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

  // 1. Crisp Dystopian Vaporware 2177 wallpaper backdrop
  Wallpaper {
    anchors.fill: parent
    lock: lock
    blur: 0.03
    dim: 0.12
    contrast: 0.04
    vignette: true
    vignetteTop: 0.18
    vignetteMiddle: 0.0
    vignetteBottom: 0.30
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Top-Left Industrial Terminal Status Placard
  Rectangle {
    anchors.left: parent.left
    anchors.top: parent.top
    anchors.leftMargin: lock.marginX
    anchors.topMargin: Math.round(lock.marginY * 0.78)
    opacity: lock.snapshotMode ? 0 : 1
    width: topBadgeRow.implicitWidth + 34
    height: 34
    radius: 2
    color: lock.hudPanel
    border.width: 1
    border.color: lock.withAlpha(lock.electricCyan, 0.55)

    // Tri-neon edge bar (Cyan / Magenta / Acid Green)
    Rectangle {
      anchors.left: parent.left
      anchors.top: parent.top
      height: parent.height / 3
      width: 3
      color: lock.electricCyan
    }
    Rectangle {
      anchors.left: parent.left
      y: parent.height / 3
      height: parent.height / 3
      width: 3
      color: lock.vaporMagenta
    }
    Rectangle {
      anchors.left: parent.left
      anchors.bottom: parent.bottom
      height: parent.height / 3
      width: 3
      color: lock.acidGreen
    }

    Row {
      id: topBadgeRow
      anchors.centerIn: parent
      anchors.horizontalCenterOffset: 2
      spacing: 10

      Rectangle {
        width: 6; height: 6
        anchors.verticalCenter: parent.verticalCenter
        color: lock.acidGreen
      }

      Text {
        text: lock.fingerprintConfigured
          ? lock.fingerprintHint(lock.tr("BIOMETRIC LINK")).toUpperCase()
          : "VHS-2177  //  INDUSTRIAL HUD"
        textFormat: Text.PlainText
        color: lock.fluorWhite
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.82)
        font.weight: Font.Medium
        font.letterSpacing: 2.4
        anchors.verticalCenter: parent.verticalCenter
      }
    }
  }

  // 3. Asymmetric Bottom-Left Industrial HUD Column
  Rectangle {
    id: hudBlock
    anchors.left: parent.left
    anchors.bottom: parent.bottom
    anchors.leftMargin: lock.marginX
    anchors.bottomMargin: lock.marginY
    width: lock.panelWidth
    height: blockCol.implicitHeight + 58
    radius: 2
    color: lock.hudPanel
    border.width: 1
    border.color: lock.weatheredConcrete

    layer.enabled: true
    layer.effect: MultiEffect {
      shadowEnabled: true
      shadowColor: lock.softShadow
      shadowBlur: 0.78
      shadowVerticalOffset: 10
    }

    // Left vertical Cyber-Neon spine gradient (Cyan -> Magenta -> Acid Green)
    Rectangle {
      anchors.left: parent.left
      anchors.top: parent.top
      anchors.bottom: parent.bottom
      anchors.margins: 6
      width: 3
      gradient: Gradient {
        GradientStop { position: 0.0; color: lock.electricCyan }
        GradientStop { position: 0.5; color: lock.vaporMagenta }
        GradientStop { position: 1.0; color: lock.acidGreen }
      }
    }

    // Inner damp-slate hairline frame
    Rectangle {
      anchors.fill: parent
      anchors.margins: 6
      color: "transparent"
      border.width: 1
      border.color: lock.withAlpha(lock.dampSlate, 0.36)
    }

    // Right-edge status pips (Electric Aqua, Hot Magenta, Acid Green)
    Column {
      anchors.right: parent.right
      anchors.top: parent.top
      anchors.rightMargin: 12
      anchors.topMargin: 12
      spacing: 5
      Rectangle { width: 5; height: 5; color: lock.electricCyan }
      Rectangle { width: 5; height: 5; color: lock.vaporMagenta }
      Rectangle { width: 5; height: 5; color: lock.acidGreen }
    }

    Column {
      id: blockCol
      anchors.left: parent.left
      anchors.right: parent.right
      anchors.verticalCenter: parent.verticalCenter
      anchors.leftMargin: 30
      anchors.rightMargin: 24
      spacing: 12

      // Eyebrow row
      Row {
        visible: !lock.hideTime
        width: parent.width
        spacing: 10

        Rectangle {
          width: 18
          height: 2
          anchors.verticalCenter: parent.verticalCenter
          color: lock.electricCyan
        }

        Text {
          text: "SECTOR 2177"
          textFormat: Text.PlainText
          color: lock.electricCyan
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.78)
          font.weight: Font.Bold
          font.letterSpacing: 2.6
        }

        Text {
          text: "//  DYSTOPIAN VAPORWARE"
          textFormat: Text.PlainText
          color: lock.vaporMagenta
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.78)
          font.weight: Font.Bold
          font.letterSpacing: 1.8
        }
      }

      // Bold Clock (HH:mm) in Fluorescent White with subtle chromatic edge
      Item {
        visible: !lock.hideTime
        width: parent.width
        height: sideClockText.implicitHeight

        Text {
          width: parent.width
          x: -1.8
          text: lock.clock("HH:mm")
          textFormat: Text.PlainText
          color: lock.electricCyan
          opacity: 0.32
          font.family: lock.displayFont
          font.pixelSize: Math.round(Style.font.baseSize * 6.0)
          font.weight: Font.Bold
          font.letterSpacing: 5
          minimumPixelSize: 30
          fontSizeMode: Text.HorizontalFit
          lineHeight: 0.92
        }

        Text {
          width: parent.width
          x: 1.8
          text: lock.clock("HH:mm")
          textFormat: Text.PlainText
          color: lock.vaporMagenta
          opacity: 0.32
          font.family: lock.displayFont
          font.pixelSize: Math.round(Style.font.baseSize * 6.0)
          font.weight: Font.Bold
          font.letterSpacing: 5
          minimumPixelSize: 30
          fontSizeMode: Text.HorizontalFit
          lineHeight: 0.92
        }

        Text {
          id: sideClockText
          width: parent.width
          text: lock.clock("HH:mm")
          textFormat: Text.PlainText
          color: lock.fluorWhite
          font.family: lock.displayFont
          font.pixelSize: Math.round(Style.font.baseSize * 6.0)
          font.weight: Font.Bold
          font.letterSpacing: 5
          minimumPixelSize: 30
          fontSizeMode: Text.HorizontalFit
          lineHeight: 0.92
        }
      }

      // Industrial Telemetry Spec Strip (Deep Alley Shadow + Neon Status Pips)
      Rectangle {
        visible: !lock.hideTime
        width: parent.width
        height: 28
        color: lock.shadowStrip
        border.width: 1
        border.color: lock.weatheredConcrete

        Row {
          anchors.left: parent.left
          anchors.leftMargin: 10
          anchors.verticalCenter: parent.verticalCenter
          spacing: 5

          Rectangle { width: 3; height: 13; color: lock.electricCyan }
          Rectangle { width: 3; height: 13; color: lock.vaporMagenta }
          Rectangle { width: 3; height: 13; color: lock.acidGreen }

          Item { width: 4; height: 1 }

          Text {
            text: "ASPHALT // #0E1015"
            textFormat: Text.PlainText
            color: lock.rainMist
            font.family: lock.monoFont
            font.pixelSize: Math.round(Style.font.baseSize * 0.72)
            font.weight: Font.Medium
            font.letterSpacing: 1.8
            anchors.verticalCenter: parent.verticalCenter
          }
        }

        Row {
          anchors.right: parent.right
          anchors.rightMargin: 10
          anchors.verticalCenter: parent.verticalCenter
          spacing: 6

          Text {
            text: "SYS OK"
            textFormat: Text.PlainText
            color: lock.acidGreen
            font.family: lock.monoFont
            font.pixelSize: Math.round(Style.font.baseSize * 0.72)
            font.weight: Font.Bold
            anchors.verticalCenter: parent.verticalCenter
          }

          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.electricCyan }
          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.vaporMagenta }
          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.acidGreen }
          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.sodiumYellow }
        }
      }

      // Date + live weather column
      Column {
        visible: !lock.hideTime
        spacing: 3

        Text {
          text: (lock.date("dddd") + "  //  " + lock.date("d MMM yyyy")).toUpperCase()
          textFormat: Text.PlainText
          color: lock.rainMist
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.92)
          font.weight: Font.Medium
          font.letterSpacing: 2.2
        }

        Text {
          visible: lock.weatherDisplay.length > 0
          text: lock.weatherDisplay
          textFormat: Text.PlainText
          color: lock.electricCyan
          font.family: lock.monoFont
          font.pixelSize: Style.font.bodySmall
          font.weight: Font.Medium
          font.letterSpacing: 1.8
        }
      }

      // Deep Alley Shadow password field
      PasswordField {
        id: field
        lock: lock
        width: parent.width
        height: 46
        radius: 2
        outlineThickness: 1
        showLockGlyph: true
        shakeOnFail: true
        textAlignment: TextInput.AlignLeft
        placeholder: lock.tr("PASSKEY")
        color: lock.shadowStrip
        textColor: lock.fluorWhite
        mutedColor: lock.dampSlate
        accentColor: lock.electricCyan
        errorColor: lock.brightCrimson
        outlineColor: lock.activeInput ? lock.brightCyan : lock.withAlpha(lock.vaporMagenta, 0.54)
        outlineErrorColor: lock.roseCrimson
      }

      Binding {
        target: field.input
        property: "color"
        value: field.revealed ? lock.fluorWhite : lock.rainMist
      }

      // Footer status row
      Row {
        width: parent.width
        spacing: 8
        opacity: lock.snapshotMode ? 0 : 1

        Rectangle {
          width: 14
          height: 2
          anchors.verticalCenter: parent.verticalCenter
          color: lock.failedAttempts > 0 ? lock.roseCrimson : lock.acidGreen
        }

        Text {
          text: lock.failedAttempts > 0
            ? lock.tr(lock.failedAttempts === 1 ? "1 ACCESS DENIED" : "%1 ACCESS DENIED").arg(lock.failedAttempts)
            : (lock.userName.toUpperCase() + "  •  TERMINAL LOCKED")
          textFormat: Text.PlainText
          color: lock.failedAttempts > 0 ? lock.brightCrimson : lock.rainMist
          font.family: lock.monoFont
          font.pixelSize: Style.font.bodySmall
          font.weight: Font.Medium
          font.letterSpacing: 1.8
        }
      }
    }
  }
}
