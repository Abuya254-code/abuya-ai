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

// Set this to the deployed Abuya AI backend URL before testing on a phone.
// Example format: https://your-api-host.example
const API_BASE_URL = ""; 

async function postJson(endpoint, payload) {
  if (!API_BASE_URL.trim()) {
    throw new Error("Backend URL is not configured yet. Add your deployed HTTPS API address in API_BASE_URL.");
  }
  const response = await fetch(`${API_BASE_URL.replace(/\\/$/, "")}${endpoint}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || `Request failed (${response.status}).`);
  }
  return data;
}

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
  const [voiceText, setVoiceText] = useState("");
  const [voiceStyle, setVoiceStyle] = useState("Narrator");
  const [voiceStatus, setVoiceStatus] = useState("Voice generation is not connected yet.");
  const [songIdea, setSongIdea] = useState("");
  const [songGenre, setSongGenre] = useState("Pop");
  const [songMood, setSongMood] = useState("Uplifting");
  const [songStatus, setSongStatus] = useState("Song brief planner is ready to connect.");
  const [videoLoading, setVideoLoading] = useState(false);
  const [songLoading, setSongLoading] = useState(false);

  const plannedSeconds = useMemo(
    () => scenes.reduce((sum, scene) => sum + scene.seconds, 0),
    [scenes]
  );

  async function createPlan() {
    if (!prompt.trim()) {
      setStatus("Write a video idea first.");
      return;
    }
    setVideoLoading(true);
    setStatus("Sending your video idea to Abuya AI...");
    try {
      const data = await postJson("/video/plan", {
        prompt: prompt.trim(),
        duration_seconds: duration
      });
      const nextScenes = data.scenes.map(scene => ({
        id: scene.scene_number,
        title: scene.title,
        seconds: scene.duration_seconds,
        description: scene.description
      }));
      setScenes(nextScenes);
      setStatus(`Backend created ${data.scene_count} scenes. Video file generation is not connected yet.`);
    } catch (error) {
      setStatus(error.message || "Could not reach the Abuya AI backend.");
    } finally {
      setVideoLoading(false);
    }
  }

  async function prepareSong() {
    if (!songIdea.trim()) {
      setSongStatus("Describe your song idea first.");
      return;
    }
    setSongLoading(true);
    setSongStatus("Preparing your song brief...");
    try {
      const data = await postJson("/music/brief", {
        idea: songIdea.trim(),
        genre: songGenre,
        mood: songMood,
        duration_seconds: 120
      });
      setSongStatus(`Song brief prepared: ${data.genre}, ${data.mood}. Audio generation is not connected yet.`);
    } catch (error) {
      setSongStatus(error.message || "Could not reach the Abuya AI backend.");
    } finally {
      setSongLoading(false);
    }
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

            <TouchableOpacity style={styles.primaryButton} onPress={createPlan} disabled={videoLoading}>
              <Text style={styles.primaryButtonText}>{videoLoading ? "Creating plan..." : "Create scene plan"}</Text>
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
          <View>
            <Text style={styles.heading}>NEXUS V · VOICE STUDIO</Text>
            <Text style={styles.sectionText}>Turn your own text into spoken audio. Choose a narration style and prepare your voice request.</Text>
            <Text style={styles.label}>TEXT TO SPEAK</Text>
            <TextInput style={styles.prompt} multiline textAlignVertical="top" placeholder="Write the words you want Abuya AI to speak..." placeholderTextColor="#888" value={voiceText} onChangeText={setVoiceText} />
            <Text style={styles.label}>VOICE STYLE</Text>
            <View style={styles.choiceRow}>
              {["Narrator", "Friendly", "News", "Calm"].map(value => (
                <TouchableOpacity key={value} style={[styles.choice, voiceStyle === value && styles.choiceActive]} onPress={() => setVoiceStyle(value)}>
                  <Text style={[styles.choiceText, voiceStyle === value && styles.choiceTextActive]}>{value}</Text>
                </TouchableOpacity>
              ))}
            </View>
            <TouchableOpacity style={styles.primaryButton} onPress={() => setVoiceStatus(voiceText.trim() ? "Your voice request is prepared. Connect a speech service to create audio." : "Enter some text before preparing a voice request.")}>
              <Text style={styles.primaryButtonText}>Prepare voice request</Text>
            </TouchableOpacity>
            <Text style={styles.status}>{voiceStatus}</Text>
            <Text style={styles.note}>Audio playback and downloadable voice files will be added after a speech-generation service is connected.</Text>
          </View>
        ) : selected === "Nexus M" ? (
          <View>
            <Text style={styles.heading}>NEXUS M · SONG STUDIO</Text>
            <Text style={styles.sectionText}>Describe an original song, then choose its sound and mood.</Text>
            <Text style={styles.label}>SONG IDEA</Text>
            <TextInput style={styles.prompt} multiline textAlignVertical="top" placeholder="Example: An uplifting song about never giving up..." placeholderTextColor="#888" value={songIdea} onChangeText={setSongIdea} />
            <Text style={styles.label}>GENRE</Text>
            <View style={styles.choiceRow}>
              {["Pop", "Afrobeat", "Hip-hop", "Acoustic"].map(value => (
                <TouchableOpacity key={value} style={[styles.choice, songGenre === value && styles.choiceActive]} onPress={() => setSongGenre(value)}>
                  <Text style={[styles.choiceText, songGenre === value && styles.choiceTextActive]}>{value}</Text>
                </TouchableOpacity>
              ))}
            </View>
            <Text style={styles.label}>MOOD</Text>
            <View style={styles.choiceRow}>
              {["Uplifting", "Peaceful", "Energetic", "Emotional"].map(value => (
                <TouchableOpacity key={value} style={[styles.choice, songMood === value && styles.choiceActive]} onPress={() => setSongMood(value)}>
                  <Text style={[styles.choiceText, songMood === value && styles.choiceTextActive]}>{value}</Text>
                </TouchableOpacity>
              ))}
            </View>
            <TouchableOpacity style={styles.primaryButton} onPress={prepareSong} disabled={songLoading}>
              <Text style={styles.primaryButtonText}>{songLoading ? "Preparing..." : "Prepare song request"}</Text>
            </TouchableOpacity>
            <Text style={styles.status}>{songStatus}</Text>
            <Text style={styles.note}>Music generation and audio export are not connected yet. We will use original song content.</Text>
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
  choiceRow: { flexDirection: "row", flexWrap: "wrap", marginBottom: 4 },
  choice: { backgroundColor: "#202033", paddingVertical: 10, paddingHorizontal: 13, borderRadius: 9, borderWidth: 1, borderColor: "#34344A", marginRight: 7, marginBottom: 8 },
  choiceActive: { backgroundColor: "#7653D6", borderColor: "#A78BFA" },
  choiceText: { color: "#CCC", fontWeight: "bold", fontSize: 12 },
  choiceTextActive: { color: "white" },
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
