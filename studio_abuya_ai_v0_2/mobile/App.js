import React, { useMemo, useState } from "react";
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
  SafeAreaView
} from "react-native";

const models = [
  ["Nexus L", "Language"],
  ["Nexus I", "Image"],
  ["Nexus V", "Voice"],
  ["Nexus X", "Video"],
  ["Nexus M", "Music"]
];
const durations = [15, 30, 60, 90, 120];

function makeScenePlan(prompt, totalSeconds) {
  const count = Math.ceil(totalSeconds / 8);
  const titles = [
    "Opening shot", "Introduce the subject", "Build the story",
    "A closer look", "The main moment", "A change of scene",
    "Show the details", "The turning point", "Final sequence",
    "Closing shot", "End card", "Final moment"
  ];
  const cleanPrompt = prompt.trim();
  return Array.from({ length: count }, (_, index) => {
    const seconds = Math.min(8, totalSeconds - index * 8);
    return {
      id: index + 1,
      title: titles[index % titles.length],
      seconds,
      description: index === 0
        ? `Establish the setting for: ${cleanPrompt}`
        : index === count - 1
          ? "Bring the story to a clear, satisfying ending."
          : `Continue the story of ${cleanPrompt} with a consistent look and smooth action.`
    };
  });
}

export default function App() {
  const [selected, setSelected] = useState("Nexus X");
  const [prompt, setPrompt] = useState("");
  const [duration, setDuration] = useState(30);
  const [scenes, setScenes] = useState([]);
  const [status, setStatus] = useState("No scene plan yet.");

  const plannedSeconds = useMemo(
    () => scenes.reduce((sum, scene) => sum + scene.seconds, 0),
    [scenes]
  );

  function createPlan() {
    if (!prompt.trim()) {
      setStatus("Write a video idea first.");
      return;
    }
    const nextScenes = makeScenePlan(prompt, duration);
    setScenes(nextScenes);
    setStatus("Scene outline created. Video generation is not connected yet.");
  }

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView contentContainerStyle={styles.content}>
        <Text style={styles.logo}>ABUYA AI</Text>
        <Text style={styles.subtitle}>Studio Abuya AI · Nexus workspace</Text>

        <View style={styles.hero}>
          <Text style={styles.heroTitle}>Create with Abuya Nexus</Text>
          <Text style={styles.heroText}>Five AI workspaces. One creative studio.</Text>
        </View>

        <Text style={styles.heading}>AI WORKSPACES</Text>
        <View style={styles.workspaceGrid}>
          {models.map(([name, type]) => (
            <TouchableOpacity
              key={name}
              style={[styles.model, selected === name && styles.activeModel]}
              onPress={() => setSelected(name)}
            >
              <Text style={styles.modelName}>{name}</Text>
              <Text style={styles.modelType}>{type}</Text>
            </TouchableOpacity>
          ))}
        </View>

        {selected === "Nexus X" ? (
          <View>
            <Text style={styles.heading}>NEXUS X · VIDEO STUDIO</Text>
            <Text style={styles.sectionText}>Plan a video made from short scenes. Choose a total length up to 2 minutes.</Text>

            <Text style={styles.label}>YOUR VIDEO IDEA</Text>
            <TextInput
              style={styles.prompt}
              multiline
              textAlignVertical="top"
              placeholder="Example: A young explorer discovers a hidden city..."
              placeholderTextColor="#888"
              value={prompt}
              onChangeText={setPrompt}
            />

            <Text style={styles.label}>VIDEO LENGTH</Text>
            <View style={styles.durationRow}>
              {durations.map(value => (
                <TouchableOpacity
                  key={value}
                  style={[styles.duration, duration === value && styles.durationActive]}
                  onPress={() => setDuration(value)}
                >
                  <Text style={[styles.durationText, duration === value && styles.durationTextActive]}>
                    {value < 60 ? value + "s" : value / 60 + "m"}
                  </Text>
                </TouchableOpacity>
              ))}
            </View>

            <TouchableOpacity style={styles.primaryButton} onPress={createPlan}>
              <Text style={styles.primaryButtonText}>Create scene plan</Text>
            </TouchableOpacity>
            <Text style={styles.status}>{status}</Text>

            {scenes.length > 0 && (
              <View style={styles.planBox}>
                <View style={styles.planHeader}>
                  <Text style={styles.planTitle}>YOUR SCENE PLAN</Text>
                  <Text style={styles.planCount}>{scenes.length} scenes · {plannedSeconds}s</Text>
                </View>
                {scenes.map(scene => (
                  <View key={scene.id} style={styles.scene}>
                    <View style={styles.sceneTop}>
                      <Text style={styles.sceneNumber}>SCENE {scene.id}</Text>
                      <Text style={styles.sceneTime}>{scene.seconds} sec</Text>
                    </View>
                    <Text style={styles.sceneTitle}>{scene.title}</Text>
                    <Text style={styles.sceneDescription}>{scene.description}</Text>
                    <Text style={styles.scenePending}>Generation not connected</Text>
                  </View>
                ))}
              </View>
            )}
          </View>
        ) : selected === "Nexus V" ? (
          <View style={styles.comingSoon}>
            <Text style={styles.heading}>NEXUS V · VOICE STUDIO</Text>
            <Text style={styles.comingTitle}>Voice tools are next</Text>
            <Text style={styles.sectionText}>The next build will add text-to-speech, voice selection, and audio preview controls.</Text>
            <Text style={styles.note}>No voice generation service is connected yet.</Text>
          </View>
        ) : selected === "Nexus M" ? (
          <View style={styles.comingSoon}>
            <Text style={styles.heading}>NEXUS M · MUSIC STUDIO</Text>
            <Text style={styles.comingTitle}>Song tools are planned</Text>
            <Text style={styles.sectionText}>The next build will add song ideas, genre and mood choices, and a music generation workflow.</Text>
            <Text style={styles.note}>No music generation service is connected yet.</Text>
          </View>
        ) : (
          <View style={styles.comingSoon}>
            <Text style={styles.heading}>{selected.toUpperCase()} WORKSPACE</Text>
            <Text style={styles.comingTitle}>Workspace prototype</Text>
            <Text style={styles.sectionText}>This workspace is part of the Abuya Nexus plan. Its generation tools are still being built.</Text>
          </View>
        )}

        <Text style={styles.footer}>Built step by step · Abuya Nexus</Text>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#10101D" },
  content: { padding: 18, paddingBottom: 35 },
  logo: { color: "#A78BFA", fontSize: 28, fontWeight: "bold", marginTop: 12 },
  subtitle: { color: "#AAA", marginBottom: 18 },
  hero: { backgroundColor: "#292044", padding: 20, borderRadius: 16, marginBottom: 22 },
  heroTitle: { color: "white", fontSize: 21, fontWeight: "bold" },
  heroText: { color: "#D2C6FF", marginTop: 7 },
  heading: { color: "#A78BFA", fontSize: 15, fontWeight: "bold", marginTop: 16, marginBottom: 11 },
  workspaceGrid: { flexDirection: "row", flexWrap: "wrap", justifyContent: "space-between" },
  model: { width: "31.5%", backgroundColor: "#1C1C2C", padding: 12, borderRadius: 11, marginBottom: 9, borderWidth: 1, borderColor: "#1C1C2C" },
  activeModel: { borderColor: "#A78BFA", backgroundColor: "#292044" },
  modelName: { color: "white", fontWeight: "bold", fontSize: 14 },
  modelType: { color: "#AAA", fontSize: 12, marginTop: 4 },
  sectionText: { color: "#C4C4D0", lineHeight: 21, marginBottom: 13 },
  label: { color: "#D6CCFF", fontSize: 12, fontWeight: "bold", marginTop: 12, marginBottom: 8 },
  prompt: { minHeight: 100, backgroundColor: "#202033", color: "white", borderRadius: 12, padding: 13, borderWidth: 1, borderColor: "#34344A" },
  durationRow: { flexDirection: "row", justifyContent: "space-between" },
  duration: { backgroundColor: "#202033", paddingVertical: 11, paddingHorizontal: 12, borderRadius: 9, borderWidth: 1, borderColor: "#34344A" },
  durationActive: { backgroundColor: "#7653D6", borderColor: "#A78BFA" },
  durationText: { color: "#CCC", fontWeight: "bold" },
  durationTextActive: { color: "white" },
  primaryButton: { backgroundColor: "#7653D6", padding: 15, borderRadius: 11, alignItems: "center", marginTop: 17 },
  primaryButtonText: { color: "white", fontWeight: "bold", fontSize: 15 },
  status: { color: "#B8A9EB", marginTop: 11, lineHeight: 19 },
  planBox: { marginTop: 17 },
  planHeader: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: 10 },
  planTitle: { color: "#A78BFA", fontWeight: "bold" },
  planCount: { color: "#AAA", fontSize: 12 },
  scene: { backgroundColor: "#202033", borderRadius: 12, padding: 14, marginBottom: 10, borderWidth: 1, borderColor: "#303047" },
  sceneTop: { flexDirection: "row", justifyContent: "space-between" },
  sceneNumber: { color: "#A78BFA", fontSize: 11, fontWeight: "bold" },
  sceneTime: { color: "#AAA", fontSize: 11 },
  sceneTitle: { color: "white", fontSize: 16, fontWeight: "bold", marginTop: 7 },
  sceneDescription: { color: "#C4C4D0", lineHeight: 20, marginTop: 5 },
  scenePending: { color: "#D6B56C", fontSize: 11, marginTop: 9 },
  comingSoon: { backgroundColor: "#1C1C2C", borderRadius: 14, padding: 16, marginTop: 4 },
  comingTitle: { color: "white", fontSize: 19, fontWeight: "bold", marginBottom: 8 },
  note: { color: "#D6B56C", fontSize: 12, marginTop: 5 },
  footer: { color: "#777", textAlign: "center", marginTop: 30 }
});
