package com.ecoquestra.controller;
import com.ecoquestra.dto.AuthDtos.*;import com.ecoquestra.service.AuthService;import org.springframework.web.bind.annotation.*;import org.springframework.security.core.Authentication;
@RestController @RequestMapping("/api/auth") public class AuthController{
 private final AuthService auth;public AuthController(AuthService a){auth=a;}
 @PostMapping("/register")public AuthResponse register(@RequestBody Register r){return auth.register(r);}
 @PostMapping("/login")public AuthResponse login(@RequestBody Login r){return auth.login(r);}
 @GetMapping("/me")public UserView me(Authentication a){var u=auth.current(a.getName());return new UserView(u.id,u.name,u.email,u.role.name());}
}