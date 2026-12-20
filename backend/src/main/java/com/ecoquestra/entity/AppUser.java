package com.ecoquestra.entity;
import jakarta.persistence.*; import java.time.Instant;
@Entity @Table(name="app_users") public class AppUser {
 @Id @GeneratedValue(strategy=GenerationType.IDENTITY) public Long id;
 @Column(nullable=false) public String name;
 @Column(nullable=false,unique=true) public String email;
 @Column(nullable=false) public String passwordHash;
 @Enumerated(EnumType.STRING) @Column(nullable=false) public Role role=Role.CITIZEN;
 public Instant createdAt=Instant.now();
 public enum Role { CITIZEN, AUTHORITY, TEAM }
 public AppUser(){}
 public AppUser(String n,String e,String p,Role r){name=n;email=e;passwordHash=p;role=r;}
}