package com.rbabbit.blocknight.warzone;
import java.util.*;
class Check124 {public static void main(String[] args){
 List<MultiplayerLobbyModel.Room> r=new ArrayList<>();Integer[] counts={null,0,2,4};for(int i=0;i<counts.length;i++)r.add(new MultiplayerLobbyModel.Room("r"+i,"map","name",counts[i],4,true,true,false));
 if(MultiplayerLobbyModel.visible(r,false).size()!=4)throw new AssertionError();List<MultiplayerLobbyModel.Room> show=MultiplayerLobbyModel.visible(r,true);if(show.size()!=2||show.get(0).current!=2||show.get(1).current!=4)throw new AssertionError();System.out.println("PASS actual Java native filter excludes empty and unknown, retains occupied and full");}}
