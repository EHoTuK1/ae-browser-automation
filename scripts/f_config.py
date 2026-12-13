from pydoll.protocol.fingerprint.types import (
    AudioFingerprint,
    ClientHintsFingerprint,
    FingerprintConfig,
    FontFingerprint,
    GeolocationFingerprint,
    HardwareFingerprint,
    LocaleFingerprint,
    MediaCodecsFingerprint,
    MediaDevicesFingerprint,
    MediaFeaturesFingerprint,
    MimeTypeEntry,
    NavigatorFingerprint,
    NetworkConnectionFingerprint,
    PermissionsFingerprint,
    PlatformApisFingerprint,
    PluginEntry,
    PluginsFingerprint,
    ScreenFingerprint,
    SpeechFingerprint,
    SpeechVoice,
    WebGLProfile,
    WebGPUProfile,
)



CHROME_DESKTOP = '158.0.8127.107'
UA_LINUX = (
    f'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) '
    f'Chrome/{CHROME_DESKTOP} Safari/537.36'
)
APP_LINUX = UA_LINUX[len('Mozilla/') :]
RU_LOCALE = LocaleFingerprint(languages=['ru-RU', 'ru', 'en-US', 'en'])
NOVOSIBIRKS_GEO = GeolocationFingerprint(latitude=55.0084, longitude=82.9357, accuracy=100.0)
SHADER_PRECISION_DESKTOP_GL = {
    'vertex': {
        'highFloat': [127, 127, 23],
        'mediumFloat': [127, 127, 23],
        'lowFloat': [127, 127, 23],
        'highInt': [31, 30, 0],
        'mediumInt': [31, 30, 0],
        'lowInt': [31, 30, 0],
    },
    'fragment': {
        'highFloat': [127, 127, 23],
        'mediumFloat': [127, 127, 23],
        'lowFloat': [127, 127, 23],
        'highInt': [31, 30, 0],
        'mediumInt': [31, 30, 0],
        'lowInt': [31, 30, 0],
    },
}
WEBGL_LINUX_MESA_INTEL = WebGLProfile(
    vendor='Google Inc. (Intel)',
    renderer='ANGLE (Intel, Mesa Intel(R) UHD Graphics 620 (KBL GT2), OpenGL 4.6)',
    max_texture_size=16384,
    max_renderbuffer_size=16384,
    max_cube_map_texture_size=16384,
    max_viewport_dims=[16384, 16384],
    max_3d_texture_size=2048,
    max_array_texture_layers=2048,
    max_vertex_attribs=16,
    max_vertex_uniform_vectors=1024,
    max_fragment_uniform_vectors=1024,
    max_vertex_uniform_components=4096,
    max_fragment_uniform_components=4096,
    max_combined_vertex_uniform_components=249856,
    max_combined_fragment_uniform_components=249856,
    max_varying_vectors=32,
    max_varying_components=128,
    max_vertex_output_components=128,
    max_fragment_input_components=128,
    max_texture_image_units=32,
    max_vertex_texture_image_units=32,
    max_combined_texture_image_units=64,
    max_draw_buffers=8,
    max_color_attachments=8,
    max_samples=4,
    max_uniform_buffer_bindings=72,
    max_uniform_block_size=65536,
    max_vertex_uniform_blocks=15,
    max_fragment_uniform_blocks=15,
    max_combined_uniform_blocks=30,
    uniform_buffer_offset_alignment=16,
    max_texture_lod_bias=16.0,
    max_elements_vertices=3000,
    max_elements_indices=3000,
    max_transform_feedback_interleaved_components=64,
    max_transform_feedback_separate_components=16,
    max_transform_feedback_separate_attribs=4,
    subpixel_bits=4,
    aliased_point_size_range=[1, 256],
    aliased_line_width_range=[1, 255],
    supported_extensions=[
        'EXT_clip_control',
        'EXT_color_buffer_float',
        'EXT_color_buffer_half_float',
        'EXT_conservative_depth',
        'EXT_depth_clamp',
        'EXT_disjoint_timer_query_webgl2',
        'EXT_float_blend',
        'EXT_polygon_offset_clamp',
        'EXT_render_snorm',
        'EXT_texture_compression_bptc',
        'EXT_texture_compression_rgtc',
        'EXT_texture_filter_anisotropic',
        'EXT_texture_mirror_clamp_to_edge',
        'EXT_texture_norm16',
        'KHR_parallel_shader_compile',
        'NV_shader_noperspective_interpolation',
        'OES_draw_buffers_indexed',
        'OES_sample_variables',
        'OES_shader_multisample_interpolation',
        'OES_texture_float_linear',
        'OVR_multiview2',
        'WEBGL_blend_func_extended',
        'WEBGL_clip_cull_distance',
        'WEBGL_compressed_texture_s3tc',
        'WEBGL_compressed_texture_s3tc_srgb',
        'WEBGL_debug_renderer_info',
        'WEBGL_debug_shaders',
        'WEBGL_lose_context',
        'WEBGL_multi_draw',
        'WEBGL_polygon_mode',
        'WEBGL_provoking_vertex',
        'WEBGL_stencil_texturing',
    ],
    shader_precision_formats=SHADER_PRECISION_DESKTOP_GL,
)
LINUX_FONTS = FontFingerprint(
    available_fonts=[
        'DejaVu Sans',
        'DejaVu Serif',
        'DejaVu Sans Mono',
        'Liberation Sans',
        'Liberation Serif',
        'Liberation Mono',
        'Noto Sans',
        'Noto Serif',
        'Noto Color Emoji',
        'Ubuntu',
        'Ubuntu Mono',
        'Cantarell',
        'FreeSans',
        'FreeSerif',
        'FreeMono',
        'Nimbus Sans',
        'Nimbus Roman',
        'Nimbus Mono PS',
        'URW Bookman',
        'URW Gothic',
        'C059',
        'P052',
        'Z003',
        'Droid Sans Fallback',
        'Arial',
        'Roboto',
    ]
)
DESKTOP_CHROMIUM_CODECS = MediaCodecsFingerprint(
    can_play_type={
        'video/mp4; codecs="avc1.42E01E"': 'probably',
        'video/webm; codecs="vp8"': 'probably',
        'video/webm; codecs="vp9"': 'probably',
        'video/ogg; codecs="theora"': '',
        'video/quicktime': '',
        'video/x-matroska': 'maybe',
        'audio/aac': 'probably',
        'audio/mpeg': 'probably',
        'audio/mpegurl': 'maybe',
        'audio/ogg; codecs="vorbis"': 'probably',
        'audio/wav; codecs="1"': 'probably',
        'audio/x-m4a': 'maybe',
    },
    media_source={
        'video/mp4; codecs="avc1.42E01E"': True,
        'video/webm; codecs="vp8"': True,
        'video/webm; codecs="vp9"': True,
        'video/ogg; codecs="theora"': False,
        'video/quicktime': False,
        'video/x-matroska': False,
        'audio/aac': True,
        'audio/mpeg': True,
        'audio/mpegurl': False,
        'audio/ogg; codecs="vorbis"': False,
        'audio/wav; codecs="1"': False,
        'audio/x-m4a': False,
    },
)
CHROME_PLUGINS = PluginsFingerprint(
    mime_types=[
        MimeTypeEntry(
            type='application/pdf', suffixes='pdf', description='Portable Document Format'
        ),
        MimeTypeEntry(type='text/pdf', suffixes='pdf', description='Portable Document Format'),
    ],
    plugins=[
        PluginEntry(
            name=nome,
            filename='internal-pdf-viewer',
            description='Portable Document Format',
            mime_types=[0, 1],
        )
        for nome in (
            'PDF Viewer',
            'Chrome PDF Viewer',
            'Chromium PDF Viewer',
            'Microsoft Edge PDF Viewer',
            'WebKit built-in PDF',
        )
    ],
)
DESKTOP_NETWORK = NetworkConnectionFingerprint(
    effective_type='4g',
    downlink=10.0,
    rtt=50,
    save_data=False,
)
LINUX_ABSENT_APIS = [
    'BarcodeDetector',
    'navigator.windowControlsOverlay',
    'DocumentPictureInPicture',
    'documentPictureInPicture',
]
BROWSER_BRAND_APIS = [
    'navigator.brave',
    'window.opr',
    'opr',
]
SPEECH_LINUX_RU = SpeechFingerprint(
    voices=[
        SpeechVoice(name='Russian', lang='ru-RU', local_service=True),
        SpeechVoice(name='English', lang='en-US', local_service=True),
        SpeechVoice(name='Google русский', lang='ru-RU', local_service=False),
    ]
)





LINUX_CONTAINER = FingerprintConfig(
    user_agent=UA_LINUX,
    navigator=NavigatorFingerprint(
        platform='Linux x86_64',
        vendor='Google Inc.',
        app_version=APP_LINUX,
        pdf_viewer_enabled=True,
    ),
    client_hints=ClientHintsFingerprint(
        platform_version='',
        architecture='x86',
        bitness='64',
        model='',
        form_factors=['Desktop'],
    ),
    screen=ScreenFingerprint(
        width=1920,
        height=1080,
        avail_width=1920,
        avail_height=1053,
        avail_top=27,
        avail_left=0,
        color_depth=24,
        pixel_depth=24,
        device_pixel_ratio=1.0,
        orientation_type='landscape-primary',
        orientation_angle=0,
    ),
    hardware=HardwareFingerprint(
        hardware_concurrency=4,
        device_memory=8,
        max_touch_points=0,
    ),
    locale=RU_LOCALE,
    timezone='Asia/Novosibirsk',
    geolocation=NOVOSIBIRKS_GEO,
    webgl=WEBGL_LINUX_MESA_INTEL,
    fonts=LINUX_FONTS,
    media_devices=MediaDevicesFingerprint(audio_inputs=1, audio_outputs=1, video_inputs=0),
    media_codecs=DESKTOP_CHROMIUM_CODECS,
    plugins=CHROME_PLUGINS,
    media_features=MediaFeaturesFingerprint(
        prefers_color_scheme='light',
        prefers_contrast='no-preference',
        prefers_reduced_motion='no-preference',
        prefers_reduced_transparency='no-preference',
        forced_colors='none',
        color_gamut='srgb',
    ),
    permissions=PermissionsFingerprint(
        overrides={'notifications': 'prompt', 'geolocation': 'prompt'}
    ),
    network_connection=DESKTOP_NETWORK,
    platform_apis=PlatformApisFingerprint(hidden=[*LINUX_ABSENT_APIS, *BROWSER_BRAND_APIS]),
    audio=AudioFingerprint(sample_rate=48000, max_channel_count=2),
    speech=SPEECH_LINUX_RU,
)


FINGERPRINTS: dict[str, FingerprintConfig] = {
    'linux_container': LINUX_CONTAINER,
}