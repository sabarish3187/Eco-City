package com.ecoquestra.service;
import org.springframework.beans.factory.annotation.Value;import org.springframework.stereotype.Service;import org.springframework.web.client.RestClient;import java.util.Map;
@Service public class AiClient {private final String url;public AiClient(@Value("${app.ai-url}")String u){url=u;}
 public Map analyze(String path){try{return RestClient.create().get().uri(url+"/analyze/path?path="+java.net.URLEncoder.encode(path,java.nio.charset.StandardCharsets.UTF_8)).retrieve().body(Map.class);}catch(Exception e){return Map.of("status","UNAVAILABLE","severity","MODERATE","explanation","AI service unavailable; human review required.","modelUsed",false);}}
}