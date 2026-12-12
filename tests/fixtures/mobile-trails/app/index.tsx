import * as Location from "expo-location";
import { useEffect, useState } from "react";
import { Text, View } from "react-native";

export default function Home() {
  const [pos, setPos] = useState<Location.LocationObject | null>(null);
  useEffect(() => {
    Location.requestForegroundPermissionsAsync().then(({ status }) => {
      if (status === "granted") Location.getCurrentPositionAsync().then(setPos);
    });
  }, []);
  return (
    <View style={{ flex: 1, alignItems: "center", justifyContent: "center" }}>
      <Text>{pos ? `${pos.coords.latitude.toFixed(4)}, ${pos.coords.longitude.toFixed(4)}` : "Locating..."}</Text>
    </View>
  );
}
