Shader "Keystone41/Character"
{
    Properties
    {
        [MainTexture] _BaseMap ("Color / baked reference (sRGB)", 2D) = "white" {}
        [MainColor] _BaseColor ("Tint", Color) = (1,1,1,1)
        [NoScaleOffset] _FaceMap ("RG face field (linear)", 2D) = "white" {}
        _FaceMix ("Face field amount", Range(0,1)) = 0.67
        _Roughness ("Roughness", Range(0,1)) = 0.64
        _Metallic ("Metallic", Range(0,1)) = 0
        _Band ("Band softness", Range(0,1)) = 0.23
        _Rim ("Rim", Range(0,1)) = 0.08
        _Sheen ("Sheen", Range(0,1)) = 0.04
        _OutlinePx ("Chin rim, extra pixels", Range(0,2)) = 0.22
        _Edge ("Interior edge", Range(0,1)) = 0.07
        [HideInInspector] _Style ("Style", Float) = 1
        [HideInInspector] _Family ("Surface", Float) = 0
        [HideInInspector] _Slot ("Source ID", Float) = 0
        [HideInInspector] _Cull ("Cull", Float) = 0
        [HideInInspector] _Write ("ZWrite", Float) = 1
        [HideInInspector] _Source ("Src", Float) = 1
        [HideInInspector] _Destination ("Dst", Float) = 0
        [HideInInspector] _HeadRight ("Head right", Vector) = (1,0,0,0)
        [HideInInspector] _HeadForward ("Head forward", Vector) = (0,0,-1,0)
        [HideInInspector] _HeadUp ("Head up", Vector) = (0,1,0,0)
        [HideInInspector] _HeadPivot ("Head pivot", Vector) = (0,1.45,0,1)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Name "Character"
            Tags { "LightMode"="UniversalForwardOnly" }
            Cull [_Cull]
            ZWrite [_Write]
            ZTest LEqual
            Blend [_Source] [_Destination]

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex KVertex
            #pragma fragment KFragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Radiance.hlsl"
            ENDHLSL
        }
    }
    Fallback Off
}
