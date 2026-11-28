package com.rbabbit.blocknight.warzone;
public class LobbyIpv6Check {
 public static void main(String[] args){
  int count=0;
  for(boolean ipv4:new boolean[]{false,true})for(boolean ipv6:new boolean[]{false,true})for(boolean compatible:new boolean[]{false,true})for(int current:new int[]{0,1,4}){
   MultiplayerLobbyModel.Room r=new MultiplayerLobbyModel.Room("test","Map","Room",current,4,compatible,ipv4,ipv6,false);
   if(r.joinable()!=(compatible&&(ipv4||ipv6)&&current<4))throw new AssertionError("Native join/filter mismatch");count++;
  }
  MultiplayerLobbyModel.Room r=new MultiplayerLobbyModel.Room("test","Map","Room",null,4,true,false,true,false);
  if(!r.joinable()||!r.actionLabel().equals("JOIN"))throw new AssertionError("Native IPv6-only room hidden");
  if(!MultiplayerLobbyModel.visible(java.util.List.of(r),true).isEmpty())throw new AssertionError("Hide-empty unknown count changed");
  System.out.println("PASS native lobby IPv4/IPv6/compatibility/full-room matrix: "+(count+2));
 }
}
