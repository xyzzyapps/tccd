#version 330

// Input vertex attributes
in vec2 fragTexCoord;
in vec4 colDiffuse;

// Output fragment color
out vec4 finalColor;

// Custom uniforms passed from our D application
uniform float time;
uniform vec2 resolution;
uniform float audioFreq;

void main()
{
    // Normalize coordinates based on resolution
    vec2 uv = gl_FragCoord.xy / resolution.xy;
    
    // Center coordinates (-1.0 to 1.0)
    vec2 p = -1.0 + 2.0 * uv;
    p.x *= resolution.x / resolution.y;
    
    // Plasma/Ripple wave mathematics modulated by audio frequency
    float r = length(p) * 2.0;
    
    // Pulsing frequency from audio
    float freqMod = audioFreq * 1.5;
    
    // Multi-frequency sine/cosine wave superposition
    float val = sin(p.x * 5.0 + time * 2.0) * 0.5 + 
                cos(p.y * 5.0 - time * 1.5) * 0.5;
                
    val += sin(r * 8.0 - time * 3.0 + freqMod * 4.0) * 0.5;
    
    // Dynamic color calculation (vibrant neon color cycling palette)
    float red = sin(val * 3.1415 + 0.0) * 0.5 + 0.5;
    float green = sin(val * 3.1415 + 2.094) * 0.5 + 0.5;
    float blue = sin(val * 3.1415 + 4.188) * 0.5 + 0.5;
    
    // Add a pulsing audio core glow
    float glow = 0.05 * (1.0 + freqMod * 4.0) / length(p);
    
    vec3 color = vec3(red, green, blue) * (0.7 + glow);
    
    // Clamp to valid range
    color = clamp(color, 0.0, 1.0);
    
    finalColor = vec4(color, 1.0);
}
