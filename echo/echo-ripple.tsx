// echo-ripple.tsx
// An "echoes" effect: every tap sends out rings that repeat and fade, like a sonar ping
// returning through water. Playful surface, rigorous core (Syd Barrett / Pink Floyd tribute).
// Uses only react-native's built-in Animated API, so it works in any React Native project.

import React, { useCallback, useRef, useState } from 'react';
import { Animated, Easing, GestureResponderEvent, Pressable, StyleSheet, View, ViewStyle } from 'react-native';

type Ring = { id: number; x: number; y: number; delay: number; progress: Animated.Value };

type EchoRippleProps = {
  children?: React.ReactNode;
  color?: string;       // ring color
  echoes?: number;      // how many times the ring repeats
  spacingMs?: number;   // delay between echoes
  durationMs?: number;  // lifetime of each ring
  maxScale?: number;    // final ring size relative to base size
  size?: number;        // base ring diameter
  style?: ViewStyle;
  onPress?: (event: GestureResponderEvent) => void;
};

export function EchoRipple({
  children,
  color = '#7c5cff',
  echoes = 4,
  spacingMs = 220,
  durationMs = 1600,
  maxScale = 6,
  size = 40,
  style,
  onPress,
}: EchoRippleProps) {
  const [rings, setRings] = useState<Ring[]>([]);
  const nextId = useRef(0);

  const handlePress = useCallback(
    (event: GestureResponderEvent) => {
      onPress?.(event);
      const { locationX, locationY } = event.nativeEvent;

      const created: Ring[] = Array.from({ length: echoes }, (_, i) => ({
        id: nextId.current++,
        x: locationX,
        y: locationY,
        delay: i * spacingMs,
        progress: new Animated.Value(0),
      }));

      setRings((current) => [...current, ...created]);

      created.forEach((ring) => {
        Animated.timing(ring.progress, {
          toValue: 1,
          duration: durationMs,
          delay: ring.delay,
          easing: Easing.out(Easing.cubic),
          useNativeDriver: true,
        }).start(() => {
          setRings((current) => current.filter((r) => r.id !== ring.id));
        });
      });
    },
    [echoes, spacingMs, durationMs, onPress],
  );

  return (
    <Pressable onPress={handlePress} style={[styles.container, style]}>
      {children}
      <View style={StyleSheet.absoluteFill} pointerEvents="none">
        {rings.map((ring, index) => {
          // each echo is quieter than the one before it
          const peak = Math.max(0.15, 0.6 - (index % echoes) * 0.12);
          return (
            <Animated.View
              key={ring.id}
              style={[
                styles.ring,
                {
                  width: size,
                  height: size,
                  borderRadius: size / 2,
                  borderColor: color,
                  left: ring.x - size / 2,
                  top: ring.y - size / 2,
                  opacity: ring.progress.interpolate({
                    inputRange: [0, 0.05, 1],
                    outputRange: [0, peak, 0],
                  }),
                  transform: [
                    {
                      scale: ring.progress.interpolate({
                        inputRange: [0, 1],
                        outputRange: [0.2, maxScale],
                      }),
                    },
                  ],
                },
              ]}
            />
          );
        })}
      </View>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  container: { overflow: 'hidden' },
  ring: { position: 'absolute', borderWidth: 2 },
});

// Usage:
//   <EchoRipple style={{ padding: 24 }} onPress={() => console.log('tapped')}>
//     <Text>touch me</Text>
//   </EchoRipple>
